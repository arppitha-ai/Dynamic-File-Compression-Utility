import heapq
from src.node import Node


def build_huffman_tree(frequency_table):

    heap = []

    for char, freq in frequency_table.items():

        node = Node(char, freq)

        heapq.heappush(heap, node)

    while len(heap) > 1:

        left = heapq.heappop(heap)

        right = heapq.heappop(heap)

        merged = Node(None, left.freq + right.freq)

        merged.left = left
        merged.right = right

        heapq.heappush(heap, merged)

    return heap[0]