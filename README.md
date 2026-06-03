# Dynamic File Compression Utility

## Project Overview

Dynamic File Compression Utility is a Data Structures and Algorithms (DSA) project that implements Huffman Coding for lossless file compression and decompression.

The project reads a text file, calculates character frequencies, constructs a Huffman Tree using a Min Heap (Priority Queue), generates Huffman Codes, compresses the file into a binary representation, and finally decompresses it back to the original content.

---

## Problem Statement

Traditional storage methods use a fixed number of bits for each character. This project reduces storage requirements by assigning shorter binary codes to frequently occurring characters and longer codes to less frequent characters.

---

## Objectives

* Read input text files
* Calculate character frequencies
* Build a Huffman Tree
* Generate Huffman Codes
* Compress file content
* Decompress compressed content
* Verify integrity of decompressed data
* Calculate compression ratio

---

## DSA Concepts Used

### Hash Map (Dictionary)

Used for frequency counting.

### Min Heap (Priority Queue)

Used for selecting the two minimum frequency nodes efficiently.

### Binary Tree

Used to construct the Huffman Tree.

### Greedy Algorithm

Huffman Coding repeatedly combines the two smallest frequency nodes to create an optimal prefix code.

---

## Project Workflow

Input File
↓
Frequency Table
↓
Min Heap
↓
Huffman Tree
↓
Huffman Codes
↓
Compression
↓
Compressed File
↓
Decompression
↓
Original File Recovery

---

## Folder Structure

Dynamic-File-Compression-Utility/

├── input_files/

├── compressed_files/

├── decompressed_files/

├── docs/

├── images/

├── outputs/

├── src/

├── README.md

├── requirements.txt

├── .gitignore

└── main.py

---

## Features

* Huffman Coding Compression
* Huffman Coding Decompression
* Compression Ratio Calculation
* File Verification
* Modular Code Structure
* DSA-Based Implementation

---

## Sample Output

Compression Report

Original Bits : 888

Compressed Bits : 455

Compression Saved : 48.76%

Verification

SUCCESS: Original and Decompressed files MATCH

---

## How to Run

```bash
python3 main.py
```

---

## Learning Outcomes

* File Handling in Python
* Hash Maps
* Priority Queues
* Binary Trees
* Huffman Coding
* Greedy Algorithms
* Compression Techniques
* DSA Project Development

---

## Author

Arppitha R A
