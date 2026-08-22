# LegacyRyta Manuscript Formatting Guide

Welcome to the LegacyRyta manuscript formatting guide! LegacyRyta accepts manuscripts in both Markdown (`.md`) and Microsoft Word (`.docx`) formats. This guide provides detailed instructions on how to format your document so it parses correctly and outputs beautifully into PDF or EPUB.

---

## 1. Markdown (.md) Guidelines

Markdown is the recommended format for writing manuscripts due to its clean, plain-text styling.

### Metadata & Document Settings (YAML Front Matter)
Place this block at the very top of your `.md` file to configure document information and visual presets.

```markdown
---
title: The Title of Your Book
subtitle: Optional Subtitle
author: Author Name
publisher: Publisher Name
language: en
preset: modern
paper_size: a4
margin_top: 2.5
margin_bottom: 2.5
margin_left: 3.0
margin_right: 3.0
gutter: 0.5
font_body: Lora
font_headings: Montserrat
font_dropcap: Montserrat
primary_color: "#1a5fb4"
secondary_color: "#26a269"
heading_numbering_top: keep
heading_numbering_sub: auto
---
```

### Chapter & Section Divisions
- **Chapters**: Start a new chapter using a single hash (`#`).
  ```markdown
  # Chapter 1: The Beginning
  ```
  *Note: Any paragraph immediately following a chapter heading is parsed as a chapter subtitle if it matches specific naming conventions, or you can configure it inside the GUI.*
- **Subheadings**: Use double (`##`), triple (`###`), or quadruple (`####`) hashes for sections and subsections.
  ```markdown
  ## Section 1: The Spark
  ### Subsection A: Initial Ideas
  ```

### Paragraphs & Inline Formatting
Standard paragraphs require no special tags. Just separate them with a blank line.
- **Bold**: Use `**text**` or `__text__` to make text **bold**.
- **Italic**: Use `*text*` or `_text_` to make text *italic*.
- **Monospace (Code)**: Use backticks `` `text` `` for `monospace text`.
- **Links**: Use `[Text](URL)` format (e.g., [LegacyRyta](https://github.com/google/legacyryta)).

### Lists
LegacyRyta supports both bulleted and numbered lists.
- **Bulleted Lists**: Use dashes (`-`), asterisks (`*`), or bullet characters (`•`).
  ```markdown
  - First item
  - Second item
  - Third item
  ```
- **Numbered Lists**: Use numbers followed by periods.
  ```markdown
  1. Step one
  2. Step two
  3. Step three
  ```

### Quotes
Use the standard blockquote symbol (`>`) at the start of a paragraph.
```markdown
> "This is a quote block. LegacyRyta will style it as a blockquote block with a styled left border."
```

### Callouts (Admonitions)
Use triple-colons (`:::`) with an admonition type to create styled highlight blocks. Supported types: `note`, `warning`, `tip`, `info`, `caution`, `danger`, `quote`.
```markdown
::: callout-note Title of Note
This is the content of the note box. It can span multiple lines.
:::

::: callout-warning Warning Title
Be careful when applying these settings!
:::
```

### Tables
Use standard Markdown table syntax. You can optionally place a caption line at the end.
```markdown
| Header 1 | Header 2 | Header 3 |
| --- | --- | --- |
| Row 1 Col 1 | Row 1 Col 2 | Row 1 Col 3 |
| Row 2 Col 1 | Row 2 Col 2 | Row 2 Col 3 |

Table Caption (optional)
```

### Images
Insert images using the standard markdown image syntax:
```markdown
![Image Caption](images/my_image.png)
```

### Comments
Use HTML comment syntax to insert comments that won't appear in the final printed document:
```markdown
<!-- This is an internal comment or editorial note -->
```

---

## 2. Word (.docx) Guidelines

For users who prefer Microsoft Word, LegacyRyta provides a robust importer that maps Word formatting styles to its database structure.

### Option A: Metadata & Style Configurations (Inline Table / YAML Block)
To configure your book settings in Word, you can use either of the following two methods:

#### Method 1: Metadata Table (Easiest)
Insert a standard Word table at the very beginning of the document with two columns, containing the configuration keys and their values:

| Key | Value |
| --- | --- |
| Title | The Title of Your Book |
| Author | Author Name |
| Subtitle | Optional Subtitle |
| Preset | modern |
| Font Body | Lora |
| Font Headings | Montserrat |

*Note: This table is parsed for configurations only and will not appear in the body of your book.*

#### Method 2: YAML Block
Write a block of text at the very top of your document delimited by three dashes (`---`):
```text
---
Title: The Title of Your Book
Author: Author Name
Preset: modern
Font Body: Lora
---
```

### Option B: Word Custom Document Properties
If you do not want to put a configuration block inside the text, you can set them using Word's Custom Document Properties:
1. In Word, go to **File** -> **Info** -> **Properties** -> **Advanced Properties**.
2. Go to the **Custom** tab.
3. Add properties like `preset`, `font_body`, `font_headings`, `margin_top` as text properties.

### Document Structure & Styles
LegacyRyta maps native Microsoft Word formatting styles to structural elements:

- **Chapters (Heading 1)**: Apply the **Heading 1** paragraph style. Normal text prefixed with a single hash (`# `) will also be split into a new chapter.
- **Chapter Subtitles**: Place a paragraph styled as **Subtitle** immediately following a Heading 1 chapter title.
- **Subheadings (Heading 2, 3, 4)**: Apply **Heading 2**, **Heading 3**, or **Heading 4** styles (or prefix normal paragraphs with `##` or `###`).
- **Lists**: Use standard bulleted/numbered paragraph styles, or prefix lines with standard bullet/numbered characters. Contiguous list items will be grouped.
- **Blockquotes**: Apply paragraph styles containing the word **"quote"** in their name, or prefix the paragraph with the `>` character.
- **Tables**: Insert a standard Word table. The first row will be parsed as headers, and the subsequent rows as content.
- **Images**: Insert images inline. LegacyRyta will extract them, save them locally, and auto-reference them with any caption text.
- **Callouts**: Wrap your callout block content with triple colons, just like in Markdown:
  ```text
  ::: callout-tip Tip Title
  This is a tip box inside Word.
  :::
  ```
- **Comments**: Insert standard Microsoft Word comments (Review -> New Comment). LegacyRyta reads native Word comments and imports them as editable comments in your workspace editor!

---

## 3. Best Practices for Both Formats

1. **Chapter Separation**: Always use a clean Heading 1 style or `# ` to start a new chapter. Avoid separating chapters using empty spaces or Page Breaks.
2. **Font Names**: Use the exact names of fonts installed in LegacyRyta (e.g., `Lora`, `Montserrat`, `Cinzel`, `Roboto`). You can download Google Fonts in the system preferences modal.
3. **Consistency**: Use the template files below as starting points for your manuscripts!
