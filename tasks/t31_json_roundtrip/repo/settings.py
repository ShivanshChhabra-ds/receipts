from store_json import load, save


def round_trip(path, cfg):
    """Save cfg, load it back. Sets are stored as sorted lists and dates as YYYY-MM-DD."""
    save(path, cfg)
    return load(path)
