def decompress_text(compressed_data, codes):

    reverse_codes = {}

    for character, code in codes.items():
        reverse_codes[code] = character

    current_code = ""
    decompressed_text = ""

    for bit in compressed_data:

        current_code += bit

        if current_code in reverse_codes:

            decompressed_text += reverse_codes[current_code]
            current_code = ""

    return decompressed_text