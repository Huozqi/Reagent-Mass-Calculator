[中文](#rmcreagent-mass-calculator投料量计算器) | [English](#rmc---reagent-mass-calculator)

# RMC（Reagent Mass Calculator）投料量计算器

一个面向化学实验的桌面投料量计算工具：输入底物信息与各试剂当量/含量/密度后，自动计算所需质量与体积，并支持从本地试剂数据库按 CAS/名称查询与填充。

## 功能特性

- 底物参数：名称、分子量、投料质量、含量
- 试剂清单：名称、分子量、密度、含量、当量 → 自动计算质量/体积/mmol
- CAS/名称查询：从本地 `reagents_db.csv` 搜索并一键填充到底物或试剂
- 结构式预览（可选）：安装 RDKit 后可根据 SMILES 绘制分子结构
- 右键菜单：复制行、删除、保存到数据库
- 中英双语界面切换

## 项目结构

- 主程序：[RMC.py](./RMC.py)
- 试剂数据库：[reagents_db.csv](./reagents_db.csv)
- Python 依赖：`requirements.txt`

## 环境要求

- Windows（本项目为桌面 GUI，默认在 Windows 上使用）
- Python 3.10（推荐）
- 标准库：tkinter（随 Python 提供）

第三方依赖：

- `customtkinter`
- `Pillow`
- `rdkit`（可选，用于结构式绘制）

## 安装与运行

### 方式 A：pip（最简）

```bash
pip install -r requirements.txt
python RMC.py
```

说明：

- `requirements.txt` 中包含 `rdkit-pypi`，在部分 Windows 环境下可能需要改用 Conda 安装 RDKit（见下文）。

### 方式 B：Conda（推荐，尤其是需要 RDKit 时）

```bash
conda create -n rmc -c conda-forge python=3.10 rdkit pillow pip
conda activate rmc
pip install customtkinter
python RMC.py
```

## 试剂数据库（reagents_db.csv）

程序会读取同目录的 `reagents_db.csv` 作为本地数据库，支持按 CAS 或 Name 模糊匹配。

当前 CSV 表头示例：

```text
SMILES,CAS_ref,Name,Density,UNIT,INCHI_KEY,CAS,MW
```

字段说明（常用）：

- `CAS` / `CAS_ref`：CAS 号（用于搜索与去重）
- `Name`：化合物名称
- `MW`：分子量（g/mol）
- `Density`：密度
- `UNIT`：密度单位（如 `g/cm3`）
- `SMILES`：用于结构式绘制（可为空或 `-`）

##  EXE 文件
在release 页面下载 EXE 文件，无需安装 Python。

## 常见问题

### 1) RDKit 安装失败怎么办？

在 Windows 上，RDKit 往往建议使用 Conda 安装：

```bash
conda create -n rmc -c conda-forge python=3.10 rdkit
```

然后在该环境中安装其余依赖并运行程序。

### 2) 不装 RDKit 能用吗？

能用。仅结构式绘制会提示 `[RDKit未安装]`，其余计算与查询功能不受影响。

## 许可证
[MIT](./LICENSE)

---

# RMC - Reagent Mass Calculator

A desktop reagent mass calculator tool for chemical experiments: automatically calculates required mass and volume based on substrate information and reagent equivalents/purity/density. Supports searching and filling from a local reagent database by CAS/Name.

## Features

- **Substrate Parameters**: Name, Molecular Weight (MW), Mass, Purity
- **Reagent List**: Name, MW, Density, Purity, Equivalents (Eq) → Automatically calculates Mass/Volume/mmol
- **CAS/Name Search**: Search and one-click fill into substrate or reagent fields from local `reagents_db.csv`
- **Structure Preview (Optional)**: Draws molecular structures based on SMILES if RDKit is installed
- **Context Menu**: Copy row, Delete, Save to database
- **Bilingual Interface**: Switch between Chinese and English

## Project Structure

- Main Program: [RMC.py](./RMC.py)
- Reagent Database: [reagents_db.csv](./reagents_db.csv)
- Python Dependencies: `requirements.txt`

## Requirements

- **Windows** (This project is a desktop GUI, designed for Windows by default)
- **Python 3.10** (Recommended)
- **Standard Library**: tkinter (Included with Python)

**Third-party Dependencies**:

- `customtkinter`
- `Pillow`
- `rdkit` (Optional, for structure drawing)

## Installation & Running

### Method A: pip (Simplest)

```bash
pip install -r requirements.txt
python RMC.py
```

Note:
- `requirements.txt` includes `rdkit-pypi`. On some Windows environments, you may need to use Conda to install RDKit (see below).

### Method B: Conda (Recommended, especially for RDKit)

```bash
conda create -n rmc -c conda-forge python=3.10 rdkit pillow pip
conda activate rmc
pip install customtkinter
python RMC.py
```

## Reagent Database (reagents_db.csv)

The program reads `reagents_db.csv` in the same directory as the local database, supporting fuzzy matching by CAS or Name.

Current CSV Header Example:

```text
SMILES,CAS_ref,Name,Density,UNIT,INCHI_KEY,CAS,MW
```

Field Descriptions (Common):

- `CAS` / `CAS_ref`: CAS Number (for search and deduplication)
- `Name`: Compound Name
- `MW`: Molecular Weight (g/mol)
- `Density`: Density
- `UNIT`: Density Unit (e.g., `g/cm3`)
- `SMILES`: For structure drawing (can be empty or `-`)

## EXE File
Download the EXE file from the release page, no Python installation required.

## FAQ

### 1) What if RDKit installation fails?

On Windows, it is often recommended to install RDKit using Conda:

```bash
conda create -n rmc -c conda-forge python=3.10 rdkit
```

Then install the remaining dependencies and run the program in that environment.

### 2) Can I use it without RDKit?

Yes. Only the structure drawing will show `[RDKit Not Installed]`; other calculation and search functions are unaffected.

## License
[MIT](./LICENSE)
