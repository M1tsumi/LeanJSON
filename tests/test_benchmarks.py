from leanjson.benchmarks import run_benchmarks


def test_run_benchmarks_basic():
    results = run_benchmarks(iterations=10, mode="both")
    assert "json.loads" in results
    assert "leanjson.loads" in results
    assert "json.dumps" in results
    assert "leanjson.dumps" in results
    for value in results.values():
        assert value >= 0
