from chunking import chunk


def batches(records, batch_size=3):
    return [[r.upper() for r in c] for c in chunk(list(records), batch_size)]
