def compress_text(text, codes):

    compressed_data = ""

    for character in text:
        compressed_data += codes[character]

    return compressed_data