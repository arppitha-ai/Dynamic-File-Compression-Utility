import heapq


def build_heap(frequency_table):

    heap = []

    for character, frequency in frequency_table.items():

        heapq.heappush(
            heap,
            (frequency, character)
        )

    return heap