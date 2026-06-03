from src.frequency import calculate_frequency
from src.huffman_tree import build_huffman_tree
from src.huffman_codes import generate_codes
from src.compressor import compress_text
from src.decompressor import decompress_text
from src.file_operations import read_file, save_file


def main():

    input_file = "input_files/sample.txt"

    content = read_file(input_file)

    frequency_table = calculate_frequency(content)

    root = build_huffman_tree(frequency_table)

    codes = generate_codes(root)

    compressed_data = compress_text(content, codes)

    save_file(
        "compressed_files/compressed.txt",
        compressed_data
    )

    decompressed_text = decompress_text(
        compressed_data,
        codes
    )

    save_file(
        "decompressed_files/decompressed.txt",
        decompressed_text
    )

    original_bits = len(content) * 8
    compressed_bits = len(compressed_data)

    compression_saved = (
        (original_bits - compressed_bits)
        / original_bits
    ) * 100

    print("Compression Report")
    print("----------------------")

    print(f"Original Bits   : {original_bits}")
    print(f"Compressed Bits : {compressed_bits}")
    print(f"Compression Saved : {compression_saved:.2f}%")

    print("\nVerification")
    print("----------------------")

    if content == decompressed_text:
        print("SUCCESS: Original and Decompressed files MATCH")
    else:
        print("ERROR: Files DO NOT MATCH")

    print("\nFiles Generated")
    print("----------------------")
    print("compressed_files/compressed.txt")
    print("decompressed_files/decompressed.txt")


if __name__ == "__main__":
    main()