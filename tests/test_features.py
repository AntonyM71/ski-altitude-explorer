import build_stats as bs


def test_features_reads_any_key_order(tmp_path):
    # OpenSkiMap switched to sorted keys in Dec 2026: lines now start with "geometry".
    path = tmp_path / "x.geojson"
    path.write_text(
        '{"type": "FeatureCollection", "features":[\n'
        '{"properties":{"id":"old"},"type":"Feature","geometry":null}\n,\n'
        '{"geometry":null,"properties":{"id":"new"},"type":"Feature"}\n'
        "]}\n",
        encoding="utf-8",
    )
    assert [f["properties"]["id"] for f in bs.features(path)] == ["old", "new"]
