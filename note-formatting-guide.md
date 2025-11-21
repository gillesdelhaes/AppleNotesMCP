# Apple Notes Formatting Guide for Claude

A comprehensive guide for instructing Claude on how to format notes properly when using the Apple Notes MCP Server.

## Overview

Apple Notes uses HTML formatting internally. To create properly formatted notes through the MCP server, Claude must follow specific HTML structure patterns. This guide explains the correct formatting approach that ensures notes render beautifully with proper line breaks, spacing, and styling.

---

## Quick Start: The Golden Rule

**The Golden Rule of Apple Notes Formatting:**

- If it's a **HEADER** or **SEPARATOR** → ends with `<br>`
- If it's **CONTENT** or a **URL** → no `<br>` at end
- If it's a **BLANK LINE** → use `<div><br></div>`

Follow this pattern and your notes will always format perfectly!

---

## Correct Formatting Structure

### 1. Title with Large Font

**Structure:** `<div>` with `<b>` tag containing `<span>` with style attribute

Example structure: Bold + Span with font-size 24px

**Example:**
```html
<div><b><span style="font-size: 24px">Your Title Here</span></b></div>
<div><br></div>
```

### 2. Section Headers

**Structure:** `<div>` with `<b>` tags, ending with `<br>` tag

This creates bold headers with proper spacing

**Example:**
```html
<div><b>Section Title</b><br></div>
<div><br></div>
```

**With emoji:**
```html
<div><b>🎯</b><b> Section Title</b><br></div>
<div><br></div>
```

### 3. Regular Text Lines

**Structure:** `<div>` wrapper around content, closing with `/div`

No br at end for regular content lines

**Example:**
```html
<div>This is regular text content that doesn't need a break.</div>
```

### 4. Separator Lines

**Structure:** `<div>` with separator characters, ending with `<br>` tag

Example: div with ━━━ characters ending in br/div

**Example:**
```html
<div>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br></div>
<div><br></div>
```

### 5. Blank Lines

**Structure:** `<div><br></div>`

Creates empty space between sections

**Example:**
```html
<div><br></div>
```

---

## Critical Pattern Guide - The Key to Success

### When to Use `<br>` at the End of a `<div>`

✅ **USE `<br>` INSIDE `<div>` for:**
- Section headers (bold text headers)
- Separator lines (━━━ lines)
- Subsection headers
- Category titles

❌ **DO NOT use `<br>` for:**
- Regular text content lines
- Description paragraphs
- Bullet point items
- URLs or links
- Price lines

### The Pattern Summary

The pattern is:
- Headers = `<div><b>text</b><br></div>`
- Content = `<div>text</div>`
- Blank = `<div><br></div>`
- Separator = `<div>characters<br></div>`

| Element Type | Pattern | Example |
|-------------|---------|---------|
| Header | `<div><b>text</b><br></div>` | `<div><b>My Header</b><br></div>` |
| Content | `<div>text</div>` | `<div>Regular content here</div>` |
| Blank Line | `<div><br></div>` | `<div><br></div>` |
| Separator | `<div>chars<br></div>` | `<div>━━━<br></div>` |

---

## Complete Formatting Example

### Title Format:
```html
<div><b><span style="font-size: 24px">Title Text</span></b></div>
<div><br></div>
```

### Section Header Format:
```html
<div><b>🎯</b><b> Section Title</b><br></div>
<div><br></div>
```

### Item Entry Format:
```html
<div><b>Item Name</b><br></div>
<div>Price info</div>
<div><br></div>
<div>Description text</div>
<div><br></div>
<div>URL link</div>
<div><br></div>
<div>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br></div>
```

### Complete Example:

```html
<div><b><span style="font-size: 24px">My Note Title</span></b></div>
<div><br></div>
<div><i>Subtitle or description</i></div>
<div><br></div>
<div>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br></div>
<div><br></div>
<div><b>🎯</b><b> Section One</b><br></div>
<div><br></div>
<div><b>Item Name</b><br></div>
<div>Price: $100</div>
<div><br></div>
<div>This is a description of the item. It can be multiple sentences and will wrap naturally in Apple Notes.</div>
<div><br></div>
<div>🔗 https://example.com</div>
<div><br></div>
<div>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br></div>
<div><br></div>
<div><b>📝</b><b> Section Two</b><br></div>
<div><br></div>
<div>More content here...</div>
<div><br></div>
<div><i>Footer text</i></div>
```

---

## Common Mistakes to Avoid

### ❌ Mistake 1: Forgetting `<br>` on Headers

**Wrong:**
```html
<div><b>Header</b></div>
```

**Correct:**
```html
<div><b>Header</b><br></div>
```

### ❌ Mistake 2: Adding `<br>` to Regular Content

**Wrong:**
```html
<div>Regular text<br></div>
```

**Correct:**
```html
<div>Regular text</div>
```

### ❌ Mistake 3: Not Using Span for Title

**Wrong:**
```html
<div><b>Title</b></div>
```

**Correct:**
```html
<div><b><span style="font-size: 24px">Title</span></b></div>
```

### ❌ Mistake 4: Forgetting Blank Lines

**Wrong:**
```
(leaving empty space without tags)
```

**Correct:**
```html
<div><br></div>
```

---

## Formatting Options

### Headings

- **Large title:** `<b>` with `<span style="font-size: 24px">`
- **Section headers:** `<b>` tags ending with `<br>`
- **Subsection headers:** `<b>` tags ending with `<br>`

### Text Styling

- **Bold:** `<b>text</b>`
- **Italic:** `<i>text</i>`
- **Underline:** `<u>text</u>`

### Lists

- **Bullet points:** Use `•` symbol or `-` at start of line
- **Numbered:** Use `1.`, `2.`, `3.` at start of line
- **Each list item** in its own `<div>`

**Example:**
```html
<div>• First item</div>
<div>• Second item</div>
<div>• Third item</div>
```

---

## Technical Notes

### 1. Character Escaping

- The MCP server handles quote escaping automatically
- Backslashes and quotes are escaped in AppleScript
- HTML tags work as-is in the body parameter

### 2. Emojis

- ✅ Emojis work perfectly in Apple Notes 🎉👍
- Include them directly in the text
- No special encoding needed
- Great for section headers and visual interest

**Example:**
```html
<div><b>🎨</b><b> Creative Section</b><br></div>
```

### 3. Links

- URLs are automatically detected and made clickable
- No need for anchor `<a>` tags
- Just include the full URL: `https://example.com`
- Put URLs in their own div line

**Example:**
```html
<div>🔗 https://example.com</div>
```

### 4. Long Text

- Long paragraphs can be in a single `<div>`
- Apple Notes will wrap text automatically
- Break into multiple `<div>`s for separate paragraphs

---

## Best Practices

1. Start with large title using `<b><span style>` format
2. Add blank line with `<div><br></div>` after title
3. Use bold tags with `<br>` for ALL section headers
4. Add empty `<div><br></div>` between major sections
5. Use visual separators (━━━) ending with `<br>`
6. Include emojis in headers for visual interest
7. Keep URLs on their own lines
8. Never put `<br>` on regular content lines
9. Always put `<br>` on headers and separators

---

## How to Verify Correct Format

When you read back via MCP, they show:
- Clean div, b, br, span tags
- Headers ending with br inside div
- Content without br at end
- No escaped characters

---

## Quick Reference Checklist

✅ Every line needs div wrapper  
✅ Title uses `<b><span>` with font-size style  
✅ Headers use `<b>` tags and END with `<br>`  
✅ Separators (━━━) END with `<br>`  
✅ Regular content has NO `<br>` at end  
✅ Blank lines use `<div><br></div>`  
✅ Emojis work perfectly 🎉  
✅ URLs auto-link, no special tags needed  
✅ Consistent spacing = readable notes

---

## Code Blocks and Technical Documentation

### For Technical Notes, Tutorials, and Code

### 1. Use H1 and H2 Tags for Major Headings

- **Main title:** `<h1>` tag wrapped in `<div>`
- **Section titles:** `<h2>` tag with emoji in font tag, followed by bold `<h2>`

**Example structure for section headers:**
```html
<div><font face=".AppleColorEmojiUI"><h2>🎯</h2></font><b><h2> Goal</h2></b></div>
```

### 2. Code Blocks Use TT Tags (Teletype/Monospace)

- Wrap code lines in `<tt>` tags for monospace font
- Start code blocks with `<div><tt><br></tt></div>` for visual separation
- Each line of code in its own `<div><tt>code here</tt></div>`

**Example single-line command:**
```html
<div><tt><br></tt></div>
<div><tt>sudo apt update</tt></div>
```

**Example multi-line code block:**
```html
<div><tt><br></tt></div>
<div><tt>docker run -d \</tt></div>
<div><tt>  -p 9000:9000 \</tt></div>
<div><tt>  --name=portainer \</tt></div>
<div><tt>  portainer/portainer-ce:latest</tt></div>
```

### 3. Inline Code Uses Small Font Span

- For inline code references within regular text
- Use: `<span style="font-size: 12px">code</span>`

**Example:**
```html
<div>Use the <span style="font-size: 12px">docker ps</span> command to list containers.</div>
```

### 4. Instruction Lists Use UL and LI Tags

- Proper HTML lists for steps or bullet points
- Structure: `<ul>` - `<li>item 1</li>` - `<li>item 2</li>` - `</ul>`

**Example:**
```html
<ul>
<li>Update the system</li>
<li>Install Docker</li>
<li>Verify installation</li>
</ul>
```

### 5. Complete Technical Note Pattern

```html
<div><h1>Note Title</h1></div>
<div><br></div>
<div><font face=".AppleColorEmojiUI"><h2>🎯</h2></font><b><h2> Goal</h2></b></div>
<div>Description of what this achieves</div>
<div><br></div>
<div><font face=".AppleColorEmojiUI"><h2>🧰</h2></font><b><h2> What you'll need</h2></b></div>
<ul>
<li>Item 1</li>
<li>Item 2</li>
</ul>
<div><br></div>
<div><font face=".AppleColorEmojiUI"><h2>🪜</h2></font><b><h2> Step-by-step setup</h2></b></div>
<div><b>1. First step title</b></div>
<div>Explanation of what to do</div>
<div><tt><br></tt></div>
<div><tt>command here</tt></div>
<div>Additional notes after command</div>
<div><br></div>
```

### 6. Warning and Info Boxes

- Use emoji with font tag for visual callouts
- Structure: `<div><font face=".AppleColorEmojiUI">⚠️</font> Note: text</div>`

**Common callout emojis:**
- ⚠️ Warnings
- 💡 Tips and pro-tips
- ✅ Success messages
- 🚨 Critical information

### 7. Code Indentation

- Make sure that code is properly indented in code blocks

### 8. Key Technical Formatting Rules

✅ Start code blocks with `<div><tt><br></tt></div>` for spacing  
✅ Each code line in its own `<div><tt>` wrapper  
✅ Use inline code span for commands in text  
✅ Use proper `<ul>`/`<li>` for instruction lists  
✅ H2 sections have emoji in font tag + bold text in h2  
✅ Regular text between code blocks doesn't need tt tags

### 9. Complete Example Reference

See the "Docker swarm setup" note in the Homelab folder for a complete, real-world example showing:
- H1/H2 heading structure
- Emoji section headers
- Code blocks with tt tags
- Inline code with font-size spans
- Proper ul/li lists
- Warning callouts
- Step-by-step formatting

This creates professional, readable technical documentation!


## Troubleshooting

### Notes Displaying Without Line Breaks

**Problem:** All text runs together without proper line breaks.

**Solution:** Check that:
- Headers end with `<br>` before `</div>`
- Blank lines use `<div><br></div>`
- Each line of content is wrapped in `<div>` tags

### Headers Not Standing Out

**Problem:** Headers look the same as regular text.

**Solution:**
- Ensure headers use `<b>` tags
- Verify the `<br>` is included before `</div>`
- Add emojis for visual distinction

### Title Not Large Enough

**Problem:** Title doesn't appear as main heading.

**Solution:**
- Use the full structure: `<div><b><span style="font-size: 24px">Title</span></b></div>`
- Don't forget the `<span>` with inline style

### Code Not Displaying in Monospace

**Problem:** Code looks like regular text.

**Solution:**
- Wrap all code lines in `<tt>` tags
- Start code blocks with `<div><tt><br></tt></div>`
- Use `<span style="font-size: 12px">` for inline code

---

## Sample Templates

### Simple Note Template

```html
<div><b><span style="font-size: 24px">Note Title</span></b></div>
<div><br></div>
<div>Brief description or subtitle</div>
<div><br></div>
<div>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br></div>
<div><br></div>
<div><b>Section One</b><br></div>
<div><br></div>
<div>Content goes here...</div>
<div><br></div>
<div>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br></div>
<div><br></div>
<div><i>Footer or notes</i></div>
```

### List with Items Template

```html
<div><b><span style="font-size: 24px">Shopping List </span></b><b><span style="font-size: 24px">🛒</span></b></div>
<div><br></div>
<div>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br></div>
<div><br></div>
<div><b>Groceries</b><br></div>
<div>• Milk</div>
<div>• Bread</div>
<div>• Eggs</div>
<div><br></div>
<div><b>Hardware Store</b><br></div>
<div>• Screws</div>
<div>• Paint brush</div>
<div><br></div>
<div><i>Created: November 2025</i></div>
```

### Technical Tutorial Template

```html
<div><h1>Tutorial Title</h1></div>
<div><br></div>
<div><font face=".AppleColorEmojiUI"><h2>🎯</h2></font><b><h2> Goal</h2></b></div>
<div>What this tutorial will help you achieve</div>
<div><br></div>
<div><font face=".AppleColorEmojiUI"><h2>🧰</h2></font><b><h2> What you'll need</h2></b></div>
<ul>
<li>Requirement 1</li>
<li>Requirement 2</li>
<li>Requirement 3</li>
</ul>
<div><br></div>
<div><font face=".AppleColorEmojiUI"><h2>🪜</h2></font><b><h2> Step-by-step</h2></b></div>
<div><b>1. First step</b></div>
<div>Explanation of the step</div>
<div><tt><br></tt></div>
<div><tt>command to run</tt></div>
<div>Additional context</div>
<div><br></div>
<div><b>2. Second step</b></div>
<div>More instructions</div>
<div><tt><br></tt></div>
<div><tt>another command</tt></div>
<div><br></div>
<div><font face=".AppleColorEmojiUI"><h2>✅</h2></font><b><h2> Verification</h2></b></div>
<div>How to verify everything worked</div>
```

---

*Created: November 2025*  
*For use with Apple Notes MCP Server*
