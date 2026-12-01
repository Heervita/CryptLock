
# CRYPTLOCK — AES-256 Secure File Locker

A Python-based desktop application for password-protected file encryption and decryption using **AES-256-GCM**, featuring an educational **AES-ECB vs AES-CBC comparison**, cloud database integration, and security activity logging.

<p align="center">
  <img src="assets/dashboard.png" width="850" alt="CRYPTLOCK Dashboard">
</p>

<p align="center">
  <b>Secure File Encryption | Cryptographic Mode Comparison | Activity Monitoring</b>
</p>

---

## Table of Contents

- [Overview](#overview)
- [Project Objectives](#project-objectives)
- [Key Features](#key-features)
- [Interface Preview](#interface-preview)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Cryptographic Implementation](#cryptographic-implementation)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Database Setup](#database-setup)
- [Running the Application](#running-the-application)
- [How to Use](#how-to-use)
- [Security Considerations](#security-considerations)
- [Testing and Validation](#testing-and-validation)
- [Future Improvements](#future-improvements)
- [Author](#author)

---

## Overview

CRYPTLOCK is a desktop-based file security application developed as part of the **Cryptography and Network Security – PBA 2** project.

The application demonstrates how cryptographic algorithms can be integrated into a practical software system to protect digital files from unauthorized access.

It uses **AES-256 in Galois/Counter Mode (GCM)** for authenticated file encryption and decryption. Users can select files, provide a password, and securely lock or unlock their files through a graphical interface.

The application also includes a separate AES-ECB versus AES-CBC comparison module to demonstrate how different block cipher modes process data and how their encryption patterns differ.

For activity management, CRYPTLOCK integrates Supabase (PostgreSQL) for cloud-based storage, with SQLite as a local fallback.

### Core Concept

```text
User Password
      |
      v
PBKDF2 Key Derivation
      |
      v
256-bit AES Key
      |
      v
AES-256-GCM Encryption
      |
      v
Encrypted .locked File
```

## Project Objectives

- Implement AES-256 encryption and decryption for real file inputs.
- Derive cryptographic keys from user passwords using PBKDF2.
- Implement authenticated encryption to detect incorrect passwords and modified ciphertext.
- Demonstrate ECB and CBC encryption modes through image comparison.
- Develop a desktop application with an intuitive graphical interface.
- Maintain encryption history and security-event records.
- Integrate cloud database storage with an offline SQLite fallback.

---

## Key Features

### 1. Secure File Locker

- Encrypt files using AES-256-GCM.
- Decrypt previously encrypted `.locked` files.
- Password-based key derivation using PBKDF2-HMAC-SHA256.
- Random salt and nonce generation.
- Authentication tag verification during decryption.
- Detection of incorrect passwords and modified encrypted data.
![File Encryption](assests/image.png)

### 2. AES-ECB vs AES-CBC Comparison

A dedicated comparison module demonstrates the differences between ECB and CBC using image data.

- **ECB (Electronic Codebook):** Encrypts each block independently. Identical plaintext blocks produce identical ciphertext blocks under the same key, potentially exposing visual patterns.
- **CBC (Cipher Block Chaining):** Combines each plaintext block with the previous ciphertext block before encryption, using an initialization vector for the first block.

This feature provides a visual demonstration of why encryption mode selection matters.

**Note:** ECB and CBC are used only for the educational comparison. The actual file locker uses AES-256-GCM.

### 3. Dashboard

The dashboard provides an overview of application activity, including encryption statistics, operation counts, failed attempts, and recent activity.

### 4. Encryption History

Maintains records of file operations, including operation type, algorithm, file size, status, and timestamp.

### 5. Security Logs

Maintains security-related event records to provide visibility into application activity.

### 6. Database Integration

- Supabase provides cloud-based PostgreSQL storage.
- SQLite provides local storage when cloud connectivity is unavailable.
- Database records contain operation metadata and security events, not original file contents or cryptographic secrets.

---

## Interface Preview

### Dashboard

<p align="center">
  <img src="assests/image2.png" width="850" alt="CRYPTLOCK Dashboard">
</p>

### File Locker

<p align="center">
  <img src="assests/image copy.png" width="850" alt="CRYPTLOCK File Locker">
</p>

### ECB vs CBC Comparison

<p align="center">
  <img src="assests/image1.png" width="850" alt="ECB and CBC Comparison">
</p>

### Encryption History

<p align="center">
  <img src="assests/imag3.png" width="850" alt="Encryption History">
</p>

### Security Logs

<p align="center">
  <img src="assests/image4.png" width="850" alt="Security Logs">
</p>

---

## System Architecture

CRYPTLOCK follows a modular architecture that separates the graphical interface, cryptographic processing, file handling, mode comparison, and database operations.


### Architecture Components

| Component | Responsibility |
|---|---|
| User Layer | Accepts file selection, password input, and operation selection. |
| Presentation Layer | Provides the desktop interface using CustomTkinter. |
| File Processing Module | Reads, validates, and processes input and encrypted files. |
| Cryptography Module | Performs PBKDF2 key derivation and AES-256-GCM encryption/decryption. |
| Mode Comparison Module | Demonstrates AES-ECB and AES-CBC using image data. |
| Database Layer | Maintains operation history and security-event records. |
| Output Layer | Produces encrypted files, recovered files, and comparison results. |

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Tkinter / CustomTkinter | Desktop graphical user interface |
| PyCryptodome | AES encryption, GCM, and PBKDF2 |
| Pillow (PIL) | Image processing and visualization |
| Supabase | Cloud database integration |
| PostgreSQL | Cloud database engine |
| SQLite | Local database fallback |
| python-dotenv | Environment variable management |
| tkinterdnd2 | Optional drag-and-drop functionality |

### Why CustomTkinter?

CustomTkinter is built on top of Tkinter and provides modern, customizable interface components.

I used it to create a consistent desktop interface with dark-mode styling, navigation panels, buttons, and interactive file-operation screens.

### Why PyCryptodome?

PyCryptodome provides the cryptographic primitives required for the project, including AES, GCM, and PBKDF2.

It allows the encryption logic to remain separate from the graphical interface.

---

## Cryptographic Implementation

### 1. AES-256

AES (Advanced Encryption Standard) is a symmetric block cipher that operates on 128-bit blocks.

AES supports three key sizes:

| Key Size | Number of Rounds |
|---|---:|
| 128 bits | 10 |
| 192 bits | 12 |
| 256 bits | 14 |

CRYPTLOCK uses AES-256 with 14 rounds of encryption.

The AES encryption process involves four primary transformations:

- **SubBytes:** Non-linear byte substitution using an S-box.
- **ShiftRows:** Cyclic shifting of rows in the state matrix.
- **MixColumns:** Mixing bytes within each column.
- **AddRoundKey:** XOR operation between the state and the round key.

The final AES round omits the MixColumns transformation.

### 2. Password-Based Key Derivation

The application does not use the user's password directly as the AES encryption key.

Instead, it uses PBKDF2-HMAC-SHA256 to derive a 256-bit key.

Configured parameters:

| Parameter | Value |
|---|---:|
| Key length | 32 bytes |
| Salt length | 16 bytes |
| PBKDF2 iterations | 600,000 |
| Hash function | SHA-256 |

A fresh random salt is generated for each encryption operation.

### 3. AES-256-GCM

The actual file locker uses AES in Galois/Counter Mode.

GCM provides authenticated encryption, combining:

- **Confidentiality:** Protects the original file contents.
- **Integrity:** Detects modifications to encrypted data.
- **Authentication:** Verifies that the encrypted data is valid for the derived key.

Configured parameters:

| Parameter | Value |
|---|---:|
| Algorithm | AES-256-GCM |
| Key size | 256 bits |
| Nonce size | 12 bytes |
| Authentication tag | 16 bytes |

### Encryption Workflow

```text
Input File
    |
    v
Generate Random Salt
    |
    v
PBKDF2-HMAC-SHA256
    |
    v
Derive 256-bit AES Key
    |
    v
Generate Random Nonce
    |
    v
AES-256-GCM Encryption
    |
    +-----------> Ciphertext
    |
    +-----------> Authentication Tag
    |
    v
Save Encrypted .locked File
```

### Decryption Workflow

```text
Encrypted .locked File
          |
          v
Read Salt, Nonce and Authentication Tag
          |
          v
Enter Original Password
          |
          v
Derive AES Key Using PBKDF2
          |
          v
AES-GCM Decryption
          |
          v
Verify Authentication Tag
          |
      +---+---+
      |       |
    Valid   Invalid
      |       |
      v       v
  Recover   Reject
   File    Operation
```

The application must verify the authentication tag before accepting recovered plaintext.

### 4. ECB vs CBC

| Property | ECB | CBC |
|---|---|---|
| Full form | Electronic Codebook | Cipher Block Chaining |
| Block processing | Independent blocks | Chained blocks |
| Initialization vector | Not required | Required |
| Repeated plaintext blocks | Produce repeated ciphertext blocks | Chaining reduces visible repetition |
| CRYPTLOCK usage | Educational comparison | Educational comparison |

---

## Project Structure

```text
CRYPTLOCK/
│
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── crypto.py
│   ├── db.py
│   ├── ecb_demo.py
│   └── utils.py
│
├── data/
│   └── .gitkeep
│
├── ui/
│   ├── __init__.py
│   ├── app.py
│   ├── comparison.py
│   ├── dashboard.py
│   ├── history.py
│   ├── locker.py
│   ├── logs.py
│   ├── theme.py
│   └── widgets.py
│
├── .env
├── .gitignore
├── main.py
├── requirements.txt
├── supabase_schema.sql
└── README.md
```
### Core Modules

| File | Description |
|---|---|
| `config.py` | Application configuration and cryptographic parameters. |
| `crypto.py` | File encryption and decryption logic. |
| `db.py` | Supabase and SQLite database operations. |
| `ecb_demo.py` | ECB/CBC comparison logic. |
| `utils.py` | Shared utility functions. |

### UI Modules

| File | Description |
|---|---|
| `app.py` | Main application window and navigation. |
| `dashboard.py` | Dashboard interface. |
| `locker.py` | File encryption and decryption interface. |
| `comparison.py` | ECB/CBC image comparison interface. |
| `history.py` | Encryption history interface. |
| `logs.py` | Security logs interface. |
| `theme.py` | Application theme configuration. |
| `widgets.py` | Reusable GUI components. |

---

## Installation

### Prerequisites

- Python 3.10 or later.
- pip package manager.
- Windows, macOS, or Linux.
- Supabase account (optional, for cloud database integration).

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd CRYPTLOCK
```

### 2. Create a Virtual Environment

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Requirements

```text
customtkinter>=5.2.2
pycryptodome>=3.20.0
supabase>=2.4.0
python-dotenv>=1.0.1
Pillow>=10.1.0
tkinterdnd2>=0.3.0
```

---

## Configuration

Create a `.env` file in the root directory.

```env
SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
SUPABASE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
```

Replace the placeholders with the credentials from your Supabase project.

**Important:**

- Never commit `.env` to GitHub.
- Never expose secret or service-role keys.
- Do not store passwords or derived encryption keys in the database.

If Supabase is not configured, the application can use its SQLite fallback, provided local database support is available.

---

## Database Setup

CRYPTLOCK uses Supabase as its primary cloud database and SQLite as a local fallback.

### Supabase Setup

1. Create a Supabase project.
2. Open the SQL Editor.
3. Execute the SQL statements in `supabase_schema.sql`.
4. Configure the Supabase URL and publishable key in `.env`.
5. Restart the application.

### Database Tables

**1. file_operations**

Stores operation metadata such as:

- File name
- Operation type
- Algorithm
- File size
- Operation status
- Details
- Timestamp

**2. security_logs**

Stores security-related events such as:

- Event type
- Severity
- Message
- Timestamp

The database stores metadata and logs only. Original files, passwords, salts, and derived encryption keys should not be stored.

> Before deploying the application beyond a controlled demonstration, configure appropriate Supabase Row Level Security (RLS) policies and access permissions.

---

## Running the Application

After installing dependencies and configuring the environment, run:

```bash
python main.py
```

The CRYPTLOCK desktop application should launch.

---

## How to Use

### Encrypt a File

1. Open the File Locker section.
2. Select the file to encrypt.
3. Enter a password.
4. Start the encryption operation.
5. The application generates an encrypted `.locked` file.

### Decrypt a File

1. Select the corresponding `.locked` file.
2. Enter the original password.
3. Start the decryption operation.
4. The application verifies the authentication tag.
5. If verification succeeds, the original file is recovered.

### Compare ECB and CBC

1. Open the ECB vs CBC section.
2. Select an image.
3. Run the comparison.
4. View the original, ECB-encrypted, and CBC-encrypted outputs.
5. Observe the difference in visible image patterns.

### Review Application Activity

- Open Encryption History to inspect file operations.
- Open Security Logs to inspect security events.
- Check the dashboard for database connection status and activity statistics.

---

## Security Considerations

- Use strong passwords to improve resistance against password guessing.
- Generate a fresh random salt for each encryption operation.
- Never reuse a GCM nonce with the same key.
- Verify the authentication tag before accepting decrypted data.
- Never store passwords or derived encryption keys in database records.
- Protect the `.locked` file and its password.
- Configure appropriate database access policies.
- Use ECB and CBC only for educational comparison, not actual file protection.

---

## Testing and Validation

| Test Case | Expected Result |
|---|---|
| Successful encryption | An encrypted `.locked` file is generated. |
| Successful decryption | The recovered file matches the original. |
| Incorrect password | Authentication fails. |
| Modified ciphertext | GCM tag verification fails. |
| ECB/CBC comparison | Differences in block processing become visually observable. |
| Database persistence | Operation records are stored correctly. |
| Offline fallback | SQLite handles local persistence when cloud storage is unavailable. |

For round-trip testing, compare the original and recovered files byte-for-byte to verify that no data has changed.

---

## Future Improvements

- User authentication and access control.
- Improved key management and key rotation.
- Batch file encryption and decryption.
- Secure file-sharing functionality.
- More detailed security auditing.
- Automated unit and integration testing.
- Improved database access policies and user-specific records.

---

## Academic Context

Developed as part of **PBA 2 – Cryptography and Network Security**.

The project demonstrates the practical implementation of AES-256, PBKDF2, authenticated encryption, block cipher modes, desktop GUI development, and database integration.

## Author

**Heervita Mistri**  
**SAP ID:** 590012112  
**Batch:** AIML 18

---

<p align="center">
  <b>CRYPTLOCK — Secure Your Files. Protect Your Data.</b>
</p>

<p align="center">
  <i>Academic project developed using Python and modern cryptographic techniques.</i>
</p>
