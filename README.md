# Maple
### Markdown & Text Similarity Detection Engine

**Discover duplicated content. Identify overlapping documents. Understand how content is shared.**

Maple is a modular, persistent and memory-efficient document similarity detection engine designed to identify potentially duplicated and substantially overlapping content across collections of Markdown and text documents.

It uses probabilistic data structures, MinHash signatures and Locality-Sensitive Hashing (LSH) to efficiently identify candidate document pairs without requiring exhaustive pairwise comparisons.

Beyond similarity detection, Maple provides detailed Markdown reports that help understand shared and unique content between documents, along with shell utilities for safely inspecting and selectively removing files when desired.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Why Maple?](#why-maple)
- [How It Works](#how-it-works)
- [Similarity Detection](#similarity-detection)
- [Architecture](#architecture)
- [Performance and Memory Management](#performance-and-memory-management)
- [Persistence and Incremental Processing](#persistence-and-incremental-processing)
- [Installation](#installation)
- [Usage](#usage)
- [Command-Line Arguments](#command-line-arguments)
- [Understanding Similarity](#understanding-similarity)
- [Reports](#reports)
- [Safe File Management](#safe-file-management)
- [Use Cases](#use-cases)
- [Limitations](#limitations)
- [Development](#development)
- [Future Improvements](#future-improvements)
- [License](#license)

---

## Overview

Finding duplicated or substantially similar documents becomes increasingly expensive as the number of documents grows.

A straightforward approach compares every document against every other document. This results in quadratic pairwise comparison growth.

For N documents, the number of unique pairs is:

\[
\frac{N(N-1)}{2}
\]

For 6,000 documents, that is 17,997,000 potential pairs.

Performing detailed comparisons across every pair can become expensive in terms of CPU time, memory consumption and disk operations.

Maple addresses this problem through approximate similarity detection.

Instead of exhaustively comparing every document, Maple generates compact MinHash signatures and uses LSH to identify promising candidate pairs for further analysis.

This approach makes large-scale document similarity discovery more practical.

## Features

### Similarity Detection
- Approximate Jaccard similarity estimation.
- MinHash-based document fingerprinting.
- LeanMinHash for compact signature representation.
- Locality-Sensitive Hashing for candidate retrieval.
- Configurable shingle size and similarity threshold.
- Configurable MinHash permutation scheme.

### Persistence
- Persistent MinHash signature storage.
- SQLite-backed metadata and cache storage.
- SQLAlchemy-based database interaction.
- Reuse previously generated signatures.
- Avoid unnecessary recomputation across executions.

### Performance
- Thread-based concurrent processing.
- Process-based parallel processing.
- Reduced redundant computation.
- Memory-conscious processing.
- Reduced unnecessary disk reads and writes through persistence.

### Reporting
- Markdown-formatted similarity reports.
- Identification of potentially overlapping documents.
- Presentation of shared content.
- Presentation of document-specific content.
- Human-readable results for manual inspection.

### File Management
- Shell utilities for reviewing identified documents.
- Controlled and selective file removal.
- Separation between detection and destructive operations.

### Modularity
- Independent packages for individual processing stages.
- Separation of responsibilities.
- Ability to execute supported stages independently.
- Easier maintenance, debugging and extension.

---

## Why Maple?

Traditional document comparison approaches often become expensive when document collections grow.

Maple uses probabilistic similarity detection to reduce the number of detailed comparisons required.

The primary design objectives are:

1. Avoid unnecessary pairwise comparisons.
2. Reduce repeated computation.
3. Keep memory consumption manageable.
4. Make intermediate results reusable.
5. Separate processing responsibilities.
6. Provide understandable similarity reports.
7. Keep potentially destructive operations under user control.

Maple is designed to be more than a similarity percentage generator. Its objective is to make document relationships understandable and actionable.

---

## How It Works

The general processing pipeline consists of the following stages:

```text
                 Document Collections
                          |
                          v
                 Directory Discovery
                          |
                          v
                  Document Processing
                          |
                          v
                 Content Normalization
                          |
                          v
                   Shingle Generation
                          |
                          v
                 MinHash Generation
                          |
                          v
                  LeanMinHash Storage
                          |
                          v
                Persistent Cache (SQLite)
                          |
                          v
                    LSH Indexing
                          |
                          v
                Similarity Candidate Search
                          |
                          v
                 Detailed Content Analysis
                          |
                          v
                   Markdown Reports
                          |
                          v
                 Manual Review / Cleanup
```

The actual execution order may differ depending on the selected processing stage and whether reusable signatures are available.

### 1. Document Discovery

Maple accepts one or more directories containing Markdown or text documents.

Documents are discovered and prepared for subsequent processing.

### 2. Content Normalization

Document content is prepared for similarity analysis.

Normalization determines how textual content is represented before generating shingles.

The exact normalization rules depend on the implementation.

### 3. Shingle Generation

A shingle represents a sequence of consecutive words.

For example, given:

```text
The quick brown fox jumps over the lazy dog
```

With a shingle size of 3:

```text
The quick brown
quick brown fox
brown fox jumps
fox jumps over
jumps over the
over the lazy
the lazy dog
```

Shingle size influences similarity detection.

Smaller shingles can detect shorter shared sequences but may increase matches caused by common language.

Larger shingles emphasize longer matching sequences but may miss partial similarities.

### 4. MinHash Generation

Maple uses MinHash to create compact representations of document shingle sets.

Instead of retaining and comparing every shingle during candidate discovery, MinHash provides a probabilistic signature that approximates Jaccard similarity.

The number of permutations controls signature size and estimation accuracy.

### 5. LeanMinHash

LeanMinHash provides a more compact representation of MinHash signatures.

This helps reduce the storage and memory overhead associated with maintaining signatures across document collections.

### 6. LSH Candidate Retrieval

MinHash LSH identifies candidate documents that are potentially similar.

Rather than performing exhaustive detailed comparisons, LSH narrows down the candidate search space.

Candidate retrieval is approximate, so it can introduce false positives and false negatives.

### 7. Detailed Content Analysis

Candidate document pairs can be examined further to identify shared and unique content.

This stage provides more useful information than a similarity score alone.

### 8. Report Generation

Maple produces Markdown reports that present similarity findings in a human-readable format.

Users can inspect the findings before taking any action.

---

## Similarity Detection

Maple uses Jaccard similarity as the underlying similarity measure for shingle sets.

\[
J(A,B)=\frac{|A\cap B|}{|A\cup B|}
\]

Where:

- A represents the shingle set of the first document.
- B represents the shingle set of the second document.
- The intersection represents shared shingles.
- The union represents all distinct shingles.

The resulting value ranges from 0 to 1.

| Similarity | Interpretation |
|---|---|
| 0.00 | No shared shingles |
| 0.25 | Limited overlap |
| 0.50 | Moderate overlap |
| 0.75 | High overlap |
| 1.00 | Identical shingle sets |

These values are illustrative, not universal classification rules.

### MinHash estimation

MinHash estimates Jaccard similarity by comparing generated signatures.

For a signature with k permutations:

\[
\hat{J}(A,B)=
\frac{\text{Matching signature positions}}{k}
\]

Increasing the number of permutations generally improves estimation accuracy at the cost of additional processing and storage.

### LSH

Locality-Sensitive Hashing is used to retrieve candidate documents based on their MinHash signatures.

The configured threshold influences LSH parameter optimization.

The threshold is not a guarantee that every matching document will be retrieved.

---

## Architecture

Maple is organized into independent packages, with responsibilities separated across processing stages.

The architecture is intended to avoid tightly coupling discovery, similarity computation, persistence, reporting and file management.

Major technology choices:

| Technology | Purpose |
|---|---|
| Python | Application implementation |
| Datasketch | MinHash, LeanMinHash and LSH |
| SQLAlchemy | Database interaction |
| SQLite | Persistent storage |
| ThreadPoolExecutor | Concurrent I/O-oriented processing |
| ProcessPoolExecutor | Parallel CPU-oriented processing |
| Bash | File inspection and cleanup utilities |

Individual processing stages can be invoked independently where supported by the application.

This allows individual stages to be maintained, debugged and executed without necessarily running the entire pipeline.

---

## Performance and Memory Management

Maple was developed with practical resource consumption in mind.

An initial implementation using a monolithic processing function encountered substantial memory pressure and caused system instability when processing a collection of approximately 6,000 files.

The architecture was subsequently redesigned with:

- Independent processing stages.
- Concurrent execution.
- Persistent signature storage.
- LeanMinHash representations.
- Reduced redundant computation.
- More controlled data processing.

### Observed performance

| Metric | Observed result |
|---|---|
| Document collection | Approximately 6,000 files |
| Memory consumption | Approximately 512 MB |
| Disk I/O | Minimal during observed runs |
| Repeated MinHash computation | Avoided for reusable signatures |

These are observed results from the development environment, not universal performance guarantees.

Actual performance depends on document sizes, hardware, configuration and workload characteristics.

---

## Persistence and Incremental Processing

One of Maple's important design decisions is persistent MinHash storage.

Without persistence, previously processed documents would need to undergo expensive signature generation again.

Maple retains reusable signatures so that subsequent executions can avoid unnecessary computation.

Conceptually:

```text
                  Existing Document
                          |
                          v
                  Check Existing State
                          |
                    +-----+-----+
                    |           |
                  Unchanged    Changed
                    |           |
                    v           v
                Reuse Cache   Recompute
                    |           |
                    +-----+-----+
                          |
                          v
                    Update Index
```

Persistence is especially useful when analysing document collections repeatedly.

It reduces redundant processing and makes subsequent executions more efficient.

The cache must remain compatible with the configuration used to generate the signatures, including the shingle strategy, permutation count, seed and permutation scheme.

---

## Installation

### Requirements

- Python 3.14
- SQLite
- Required Python dependencies

### Install from source

Clone the repository:

```bash
git clone <REPOSITORY_URL>
cd maple
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Linux/macOS:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the project:

```bash
python -m pip install -e .
```

The command above assumes Maple has a configured Python package build system.

---

## Usage

### Basic usage

Analyse a directory containing Markdown or text documents:

```bash
maple --watchdirs ./articles
```

### Multiple directories

Analyse documents across multiple directories:

```bash
maple --watchdirs ./articles ./archive ./documentation
```

### Custom output directory

```bash
maple \
    --watchdirs ./articles \
    --outputdir ./maple-results
```

### Custom similarity threshold

```bash
maple \
    --watchdirs ./articles \
    --threshold 0.85
```

### Higher MinHash accuracy

```bash
maple \
    --watchdirs ./articles \
    --num-perm 128
```

### Custom shingle size

```bash
maple \
    --watchdirs ./articles \
    --shingle-size 5
```

### Custom permutation scheme

```bash
maple \
    --watchdirs ./articles \
    --scheme affine64
```

### Custom optimization weights

```bash
maple \
    --watchdirs ./articles \
    --weights 0.7 0.3
```

### Display help

```bash
maple --help
```

---

## Command-Line Arguments

| Argument | Default | Description |
|---|---|---|
| `--watchdirs` | Required | One or more input directories |
| `--outputdir` | Current directory | Report and cache output directory |
| `--shingle-size` | 3 | Number of consecutive words per shingle |
| `--num-perm` | 64 | Number of MinHash permutations |
| `--seed` | 1048575 | MinHash permutation seed |
| `--threshold` | 0.75 | Target LSH similarity threshold |
| `--scheme` | affine64 | MinHash permutation scheme |
| `--weights` | 0.5 0.5 | False-positive and false-negative optimization weights |

### Configuration considerations

**Shingle size**

Increasing the shingle size emphasizes longer matching sequences.

**Number of permutations**

Increasing the permutation count generally improves similarity estimation but requires additional resources.

**Threshold**

Higher thresholds target more similar documents.

**Weights**

These control the relative importance of false-positive and false-negative optimization during LSH parameter selection.

---

## Reports

Maple generates Markdown reports to make similarity findings easier to inspect.

Rather than exposing only numerical similarity scores, reports are intended to help users understand how documents relate to one another.

A conceptual example:

```text
Document A: article-original.md
Document B: article-copy.md

Estimated similarity: 0.87

Shared content:
    - Introduction
    - Installation instructions
    - Configuration examples

Unique content:
    - Article A contains additional examples.
    - Article B contains an additional conclusion.

Review status:
    Pending manual inspection
```

The example illustrates the intended presentation, not a guaranteed report schema.

---

## Safe File Management

Similarity detection and file deletion are separate responsibilities.

Maple provides shell utilities to help users inspect and selectively remove identified files.

The intention is to avoid automatically deleting documents merely because they appear similar.

Recommended workflow:

1. Generate the similarity report.
2. Inspect the candidate documents.
3. Identify the content that should be retained.
4. Review the proposed deletion.
5. Explicitly confirm removal.

Similarity does not necessarily imply duplication. Two documents may legitimately share content.

Always maintain backups before performing destructive operations.

---

## Use Cases

### 1. Duplicate Markdown Detection

Identify duplicate or substantially overlapping documents in documentation repositories.

### 2. Content Repository Maintenance

Discover redundant articles and outdated copies in large Markdown collections.

### 3. User-Generated Content Review

Identify potentially copied stories, articles and tutorials submitted by different users.

### 4. Content Provenance Investigation

Find documents sharing substantial textual content and investigate possible relationships between publications.

### 5. Editorial Workflows

Help editors discover overlapping submissions before publishing.

### 6. Documentation Auditing

Identify repeated instructions, examples and sections across documentation collections.

### 7. WordPress Content Moderation

Maple's underlying similarity detection approach can be adapted to analyse WordPress-generated content.

HTML content can first be normalized into meaningful textual content before shingle generation.

Potential applications include identifying repeated articles, substantially overlapping submissions and potentially unattributed reused content.

**Important:** Similarity detection does not establish plagiarism, authorship, publication priority or copyright infringement. These require additional evidence and human review.

---

## Limitations

Maple uses probabilistic similarity detection, and its results must be interpreted accordingly.

- LSH can return false-positive candidates.
- LSH can miss some genuinely similar documents.
- MinHash similarity is an estimate, not an exact comparison.
- Similarity depends on normalization and shingle configuration.
- Common phrases and boilerplate can contribute to similarity.
- Reordered or heavily paraphrased content may be difficult to identify using ordinary word shingles.
- Similarity alone cannot establish content ownership or plagiarism.

Maple should therefore be treated as a content analysis and candidate discovery tool rather than an automated plagiarism verdict system.

---

## Development

The project is organized into independent processing packages.

For development, individual stages can be tested and executed independently where supported.

Recommended development practices:

- Keep algorithm configuration consistent.
- Validate persistent cache compatibility.
- Test incremental processing.
- Test interrupted execution and recovery.
- Measure memory and disk I/O.
- Verify concurrency behaviour.
- Test file cleanup operations against temporary directories.
- Preserve reproducible benchmark datasets.

---

## Future Improvements

Potential areas for future development:

- HTML content extraction and normalization.
- WordPress integration.
- Incremental indexing improvements.
- Exact duplicate fingerprinting.
- Better detection of reordered content.
- Cross-document provenance graphs.
- More detailed similarity visualization.
- Benchmarking and accuracy evaluation.
- Additional database backends.
- Integration with content moderation workflows.

---

## License

[Specify the project license here.]

---

## Project

**Maple — Markdown & Text Similarity Detection Engine**

A modular approach to discovering document similarity, understanding content overlap and reducing redundant computation.