"""Bus-linked domains in the build: listed ski areas resolved to linked domains, and counted once (decision 023)."""
from collections import Counter

import pytest

from build_stats import bus_domain, bus_id, resolve_bus_links


def area(aid, name, km=10.0, parent=None):
    return {"id": aid, "name": name, "km": km, "osm_km": km, "parent": parent, "countries": ["FR"],
            "lon": 6.9, "lat": 45.9, "region": "Alps"}


def domains(*areas):
    return {a["id"]: a for a in areas}


# Two plain ski areas, plus a joined domain of two more, one of which has an OpenSkiMap sub-area.
BY_ID = domains(
    area("a", "North side", 30), area("b", "South side", 20),
    area("c", "Valley end", 15, parent="linked-cd"), area("d", "Village slope", 2, parent="linked-cd"),
    area("linked-cd", "Valley end", 17), area("c-sub", "Valley end nursery", 1, parent="c"),
)


def test_listed_areas_resolve_to_their_linked_domains():
    sets = resolve_bus_links({"Valley": ["North side", "Village slope", "Valley end nursery"]}, BY_ID, set())
    assert sets == {"Valley": ["a", "linked-cd"]}  # a joined member, by either name, brings in the joined domain


def test_a_joined_domain_sharing_a_members_name_is_not_a_match():
    assert resolve_bus_links({"Valley": ["Valley end", "North side"]}, BY_ID, set()) == {"Valley": ["linked-cd", "a"]}


def test_an_unknown_name_is_reported_and_left_out(capsys):
    sets = resolve_bus_links({"Valley": ["North side", "Nowhere", "South side"]}, BY_ID, set())
    assert sets == {"Valley": ["a", "b"]}
    assert "Nowhere" in capsys.readouterr().out


def test_fewer_than_two_linked_domains_makes_none():
    assert resolve_bus_links({"Valley": ["North side", "Nowhere"]}, BY_ID, set()) == {}
    assert resolve_bus_links({"Valley": ["Valley end", "Village slope"]}, BY_ID, set()) == {}


def test_a_name_shared_by_two_ski_areas_fails():
    by_id = BY_ID | domains(area("e", "North side"))
    with pytest.raises(SystemExit):
        resolve_bus_links({"Valley": ["North side", "South side"]}, by_id, set())


def test_a_pass_network_fails():
    with pytest.raises(SystemExit):
        resolve_bus_links({"Valley": ["North side", "South side"]}, BY_ID, {"b"})


def test_a_linked_domain_in_two_sets_fails():
    with pytest.raises(SystemExit):
        resolve_bus_links({"One": ["North side", "South side"], "Two": ["Valley end", "North side"]}, BY_ID, set())


def run(areas, km, grade=1, z=2000):
    """A run_info row: (areas, grade, bins, lo, hi, json, aspect fraction, snow)."""
    return (set(areas), grade, Counter({z: km * 1000}), z, z + 99, f'{{"i":"{"".join(sorted(areas))}"}}', 0.0,
            (0, km, False))


def build(name="Valley", members=("a", "linked-cd"), runs=None):
    by_id = {k: dict(v) for k, v in BY_ID.items()}
    runs = runs or [run({"a"}, 3), run({"a", "c"}, 2), run({"d"}, 1), run({"b"}, 5)]
    dom = bus_domain(name, list(members), by_id, {"linked-cd": ["c", "d"]}, {"c-sub": "c"}, runs, [], snow=False)
    return dom, by_id


def test_a_run_tagged_to_two_members_counts_once():
    dom, _ = build()
    assert dom["km"] == pytest.approx(6)  # 3 + 2 + 1: the shared run once, the unlisted area's run not at all
    assert dom["runs"] == 3


def test_members_are_marked_and_keep_their_own_figures():
    dom, by_id = build()
    assert by_id["a"]["bus_parent"] == by_id["linked-cd"]["bus_parent"] == dom["id"]
    assert by_id["a"]["parent"] is None and by_id["a"]["km"] == 30
    assert "bus_parent" not in by_id["b"]
    assert dom["bus"] == ["North side", "Valley end"] and dom["name"] == "Valley" and "linked" not in dom


def test_the_id_comes_from_the_name_and_survives_a_new_member():
    two, _ = build()
    three, _ = build(members=("a", "linked-cd", "b"))
    assert two["id"] == three["id"] == bus_id("Valley")
    assert two["id"].startswith("bus-")
