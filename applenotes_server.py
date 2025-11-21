#!/usr/bin/env python3
"""
Simple Apple Notes MCP Server - Interact with Apple Notes on macOS
"""
import os
import sys
import logging
import subprocess
import json
import html
from datetime import datetime, timezone
from mcp.server.fastmcp import FastMCP

# Configure logging to stderr
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger("applenotes-server")

# Initialize MCP server - NO PROMPT PARAMETER!
mcp = FastMCP("applenotes")

# === UTILITY FUNCTIONS ===

def run_applescript(script: str) -> dict:
    """Execute AppleScript and return result."""
    try:
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            return {
                'success': True,
                'output': result.stdout.strip(),
                'error': ''
            }
        else:
            return {
                'success': False,
                'output': '',
                'error': result.stderr.strip()
            }
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'output': '',
            'error': 'Command timed out after 30 seconds'
        }
    except Exception as e:
        return {
            'success': False,
            'output': '',
            'error': str(e)
        }

def escape_applescript_string(text: str) -> str:
    """Escape quotes and backslashes for AppleScript."""
    return text.replace('\\', '\\\\').replace('"', '\\"')

# === MCP TOOLS ===

@mcp.tool()
async def list_notes(folder: str = "", account: str = "iCloud") -> str:
    """List all notes with their names and folders from the specified account."""
    logger.info(f"Listing notes from account: {account}, folder: {folder}")
    
    try:
        if folder.strip():
            escaped_folder = escape_applescript_string(folder.strip())
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set notesList to ""
                    set theFolder to folder "{escaped_folder}"
                    repeat with theNote in notes of theFolder
                        set notesList to notesList & name of theNote & linefeed
                    end repeat
                    return notesList
                end tell
            end tell
            '''
        else:
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set notesList to ""
                    repeat with theNote in notes
                        set notesList to notesList & name of theNote & linefeed
                    end repeat
                    return notesList
                end tell
            end tell
            '''
        
        result = run_applescript(script)
        
        if result['success']:
            if not result['output']:
                return "✅ No notes found"
            
            notes = result['output'].strip().split('\n')
            formatted_notes = "\n".join([f"  • {note}" for note in notes if note.strip()])
            return f"📝 Notes found ({len(notes)}):\n{formatted_notes}"
        else:
            return f"❌ Error listing notes: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def create_note(title: str = "", body: str = "", folder: str = "Notes", account: str = "iCloud") -> str:
    """Create a new note with the specified title and body in the given folder."""
    logger.info(f"Creating note: {title} in folder: {folder}")
    
    if not title.strip():
        return "❌ Error: Note title is required"
    
    try:
        escaped_title = escape_applescript_string(title.strip())
        escaped_body = escape_applescript_string(body.strip())
        escaped_folder = escape_applescript_string(folder.strip())
        
        # Create HTML formatted body with title
        # html_body = f"<div><b>{html.escape(title.strip())}</b></div><div><br></div><div>{html.escape(body.strip())}</div>"
        # Don't escape body if it already contains HTML tags
        if body.strip().startswith('<div>'):
            html_body = body.strip()
        else:
            html_body = f"<div><b>{html.escape(title.strip())}</b></div><div><br></div><div>{html.escape(body.strip())}</div>"
        escaped_html = escape_applescript_string(html_body)
        
        script = f'''
        tell application "Notes"
            tell account "{account}"
                try
                    set targetFolder to folder "{escaped_folder}"
                on error
                    make new folder with properties {{name:"{escaped_folder}"}}
                    set targetFolder to folder "{escaped_folder}"
                end try
                make new note at targetFolder with properties {{body:"{escaped_html}"}}
                return "Success"
            end tell
        end tell
        '''
        
        result = run_applescript(script)
        
        if result['success']:
            return f"✅ Note '{title}' created successfully in folder '{folder}'"
        else:
            return f"❌ Error creating note: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def read_note(note_name: str = "", folder: str = "", account: str = "iCloud") -> str:
    """Read the content of a specific note by name from the specified account."""
    logger.info(f"Reading note: {note_name}")
    
    if not note_name.strip():
        return "❌ Error: Note name is required"
    
    try:
        escaped_name = escape_applescript_string(note_name.strip())
        
        if folder.strip():
            escaped_folder = escape_applescript_string(folder.strip())
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set foundNote to first note of folder "{escaped_folder}" whose name is "{escaped_name}"
                    return body of foundNote
                end tell
            end tell
            '''
        else:
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set foundNote to first note whose name is "{escaped_name}"
                    return body of foundNote
                end tell
            end tell
            '''
        
        result = run_applescript(script)
        
        if result['success']:
            return f"📖 Content of '{note_name}':\n\n{result['output']}"
        else:
            return f"❌ Error reading note: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def update_note(note_name: str = "", new_body: str = "", folder: str = "", account: str = "iCloud") -> str:
    """Update the content of an existing note by name."""
    logger.info(f"Updating note: {note_name}")
    
    if not note_name.strip():
        return "❌ Error: Note name is required"
    
    if not new_body.strip():
        return "❌ Error: New body content is required"
    
    try:
        escaped_name = escape_applescript_string(note_name.strip())
        # Don't escape the body - just handle quotes and backslashes, preserve newlines
        escaped_body = new_body.strip().replace('\\', '\\\\').replace('"', '\\"')
        
        if folder.strip():
            escaped_folder = escape_applescript_string(folder.strip())
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set foundNote to first note of folder "{escaped_folder}" whose name is "{escaped_name}"
                    set body of foundNote to "{escaped_body}"
                    return "Success"
                end tell
            end tell
            '''
        else:
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set foundNote to first note whose name is "{escaped_name}"
                    set body of foundNote to "{escaped_body}"
                    return "Success"
                end tell
            end tell
            '''
        
        result = run_applescript(script)
        
        if result['success']:
            return f"✅ Note '{note_name}' updated successfully"
        else:
            return f"❌ Error updating note: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def delete_note(note_name: str = "", folder: str = "", account: str = "iCloud") -> str:
    """Delete a note by name from the specified account."""
    logger.info(f"Deleting note: {note_name}")
    
    if not note_name.strip():
        return "❌ Error: Note name is required"
    
    try:
        escaped_name = escape_applescript_string(note_name.strip())
        
        if folder.strip():
            escaped_folder = escape_applescript_string(folder.strip())
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    delete (first note of folder "{escaped_folder}" whose name is "{escaped_name}")
                    return "Success"
                end tell
            end tell
            '''
        else:
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    delete (first note whose name is "{escaped_name}")
                    return "Success"
                end tell
            end tell
            '''
        
        result = run_applescript(script)
        
        if result['success']:
            return f"✅ Note '{note_name}' deleted successfully"
        else:
            return f"❌ Error deleting note: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def search_notes(query: str = "", account: str = "iCloud") -> str:
    """Search for notes containing the specified text in their name or body."""
    logger.info(f"Searching notes for: {query}")
    
    if not query.strip():
        return "❌ Error: Search query is required"
    
    try:
        escaped_query = escape_applescript_string(query.strip()).lower()
        
        script = f'''
        tell application "Notes"
            tell account "{account}"
                set matchingNotes to ""
                repeat with theNote in notes
                    set noteName to name of theNote
                    set noteBody to body of theNote
                    set searchText to (noteName & noteBody) as string
                    if searchText contains "{escaped_query}" then
                        set matchingNotes to matchingNotes & noteName & " | " & container of theNote & linefeed
                    end if
                end repeat
                return matchingNotes
            end tell
        end tell
        '''
        
        result = run_applescript(script)
        
        if result['success']:
            if not result['output']:
                return f"🔍 No notes found matching '{query}'"
            
            notes = result['output'].strip().split('\n')
            formatted_notes = "\n".join([f"  • {note}" for note in notes if note.strip()])
            return f"🔍 Found {len(notes)} note(s) matching '{query}':\n{formatted_notes}"
        else:
            return f"❌ Error searching notes: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def list_folders(account: str = "iCloud") -> str:
    """List all folders in the specified Notes account."""
    logger.info(f"Listing folders from account: {account}")
    
    try:
        script = f'''
        tell application "Notes"
            tell account "{account}"
                set folderList to ""
                repeat with theFolder in folders
                    set folderList to folderList & name of theFolder & linefeed
                end repeat
                return folderList
            end tell
        end tell
        '''
        
        result = run_applescript(script)
        
        if result['success']:
            if not result['output']:
                return "✅ No folders found"
            
            folders = result['output'].strip().split('\n')
            formatted_folders = "\n".join([f"  • {folder}" for folder in folders if folder.strip()])
            return f"📁 Folders found ({len(folders)}):\n{formatted_folders}"
        else:
            return f"❌ Error listing folders: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def create_folder(folder_name: str = "", account: str = "iCloud") -> str:
    """Create a new folder in the specified Notes account."""
    logger.info(f"Creating folder: {folder_name}")
    
    if not folder_name.strip():
        return "❌ Error: Folder name is required"
    
    try:
        escaped_folder = escape_applescript_string(folder_name.strip())
        
        script = f'''
        tell application "Notes"
            tell account "{account}"
                make new folder with properties {{name:"{escaped_folder}"}}
                return "Success"
            end tell
        end tell
        '''
        
        result = run_applescript(script)
        
        if result['success']:
            return f"✅ Folder '{folder_name}' created successfully"
        else:
            return f"❌ Error creating folder: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def delete_folder(folder_name: str = "", account: str = "iCloud") -> str:
    """Delete a folder from the specified Notes account - folder must be empty."""
    logger.info(f"Deleting folder: {folder_name}")
    
    if not folder_name.strip():
        return "❌ Error: Folder name is required"
    
    try:
        escaped_folder = escape_applescript_string(folder_name.strip())
        
        script = f'''
        tell application "Notes"
            tell account "{account}"
                delete folder "{escaped_folder}"
                return "Success"
            end tell
        end tell
        '''
        
        result = run_applescript(script)
        
        if result['success']:
            return f"✅ Folder '{folder_name}' deleted successfully"
        else:
            return f"❌ Error deleting folder: {result['error']}\nNote: Folder must be empty to delete"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def move_note(note_name: str = "", from_folder: str = "", to_folder: str = "", account: str = "iCloud") -> str:
    """Move a note from one folder to another."""
    logger.info(f"Moving note '{note_name}' from '{from_folder}' to '{to_folder}'")
    
    if not note_name.strip():
        return "❌ Error: Note name is required"
    
    if not to_folder.strip():
        return "❌ Error: Destination folder is required"
    
    try:
        escaped_name = escape_applescript_string(note_name.strip())
        escaped_to_folder = escape_applescript_string(to_folder.strip())
        
        if from_folder.strip():
            escaped_from_folder = escape_applescript_string(from_folder.strip())
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set foundNote to first note of folder "{escaped_from_folder}" whose name is "{escaped_name}"
                    move foundNote to folder "{escaped_to_folder}"
                    return "Success"
                end tell
            end tell
            '''
        else:
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set foundNote to first note whose name is "{escaped_name}"
                    move foundNote to folder "{escaped_to_folder}"
                    return "Success"
                end tell
            end tell
            '''
        
        result = run_applescript(script)
        
        if result['success']:
            return f"✅ Note '{note_name}' moved to folder '{to_folder}'"
        else:
            return f"❌ Error moving note: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def list_accounts() -> str:
    """List all available Notes accounts on the system."""
    logger.info("Listing Notes accounts")
    
    try:
        script = '''
        tell application "Notes"
            set accountList to ""
            repeat with theAccount in accounts
                set accountList to accountList & name of theAccount & linefeed
            end repeat
            return accountList
        end tell
        '''
        
        result = run_applescript(script)
        
        if result['success']:
            if not result['output']:
                return "✅ No accounts found"
            
            accounts = result['output'].strip().split('\n')
            formatted_accounts = "\n".join([f"  • {account}" for account in accounts if account.strip()])
            return f"👤 Available accounts ({len(accounts)}):\n{formatted_accounts}"
        else:
            return f"❌ Error listing accounts: {result['error']}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

# === RAG INTEGRATION ===

try:
    from rag_storage import NotesRAG, check_rag_availability
    RAG_AVAILABLE, RAG_MESSAGE = check_rag_availability()
    if RAG_AVAILABLE:
        rag = NotesRAG()
        logger.info(f"RAG system initialized: {RAG_MESSAGE}")
    else:
        logger.warning(f"RAG system not available: {RAG_MESSAGE}")
        rag = None
except ImportError as e:
    logger.warning(f"RAG module not available: {e}")
    RAG_AVAILABLE = False
    RAG_MESSAGE = "RAG dependencies not installed"
    rag = None

@mcp.tool()
async def index_note_for_rag(note_name: str = "", folder: str = "", account: str = "iCloud") -> str:
    """Index a note into the RAG system for semantic search."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.info(f"Indexing note for RAG: {note_name}")
    
    if not note_name.strip():
        return "❌ Error: Note name is required"
    
    try:
        # First, read the note content
        escaped_name = escape_applescript_string(note_name.strip())
        
        if folder.strip():
            escaped_folder = escape_applescript_string(folder.strip())
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set foundNote to first note of folder "{escaped_folder}" whose name is "{escaped_name}"
                    return body of foundNote
                end tell
            end tell
            '''
        else:
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set foundNote to first note whose name is "{escaped_name}"
                    return body of foundNote
                end tell
            end tell
            '''
        
        result = run_applescript(script)
        
        if not result['success']:
            return f"❌ Error reading note for indexing: {result['error']}"
        
        # Index the note
        index_result = rag.index_note(
            note_name=note_name.strip(),
            note_body=result['output'],
            account=account,
            folder=folder.strip()
        )
        
        if index_result['success']:
            return f"✅ Note '{note_name}' indexed successfully\n📊 Chunks created: {index_result['chunks_indexed']}\n📚 Total index size: {index_result['collection_size']} chunks"
        else:
            return f"❌ Error indexing note: {index_result.get('error', 'Unknown error')}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def search_notes_semantic(query: str = "", n_results: int = 5, account: str = "", folder: str = "") -> str:
    """Search notes using semantic similarity (RAG). Returns the most relevant note content based on meaning."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.info(f"Semantic search: {query}")
    
    if not query.strip():
        return "❌ Error: Search query is required"
    
    try:
        # Perform semantic search
        results = rag.search(
            query=query.strip(),
            n_results=n_results,
            account_filter=account.strip() if account.strip() else None,
            folder_filter=folder.strip() if folder.strip() else None
        )
        
        if not results:
            return f"🔍 No results found for semantic search: '{query}'"
        
        # Format results
        output = [f"🔍 Found {len(results)} relevant note chunk(s) for '{query}':\n"]
        
        for result in results:
            note_info = f"📝 {result['note_name']}"
            if result['folder']:
                note_info += f" (in {result['folder']})"
            
            output.append(f"\n{note_info}")
            output.append(f"   Relevance: {result['relevance_score']:.2%}")
            output.append(f"   Chunk {result['chunk_index'] + 1} of {result['total_chunks']}")
            output.append(f"   Content: {result['content'][:200]}..." if len(result['content']) > 200 else f"   Content: {result['content']}")
        
        return ''.join(output)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def index_all_notes(folder: str = "", account: str = "iCloud") -> str:
    """Index all notes from a folder (or all notes if no folder specified) into the RAG system."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.info(f"Indexing all notes from account: {account}, folder: {folder}")
    
    try:
        # Get list of notes
        if folder.strip():
            escaped_folder = escape_applescript_string(folder.strip())
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set notesList to {{}}
                    set theFolder to folder "{escaped_folder}"
                    repeat with theNote in notes of theFolder
                        set end of notesList to {{name:(name of theNote), body:(body of theNote)}}
                    end repeat
                    return notesList
                end tell
            end tell
            '''
        else:
            script = f'''
            tell application "Notes"
                tell account "{account}"
                    set notesList to {{}}
                    repeat with theNote in notes
                        set end of notesList to {{name:(name of theNote), body:(body of theNote)}}
                    end repeat
                    return notesList
                end tell
            end tell
            '''
        
        result = run_applescript(script)
        
        if not result['success']:
            return f"❌ Error getting notes list: {result['error']}"
        
        # Parse the AppleScript result (this is tricky, so we'll use a different approach)
        # Let's use the existing list_notes and then index each one
        if folder.strip():
            escaped_folder = escape_applescript_string(folder.strip())
            list_script = f'''
            tell application "Notes"
                tell account "{account}"
                    set notesList to ""
                    set theFolder to folder "{escaped_folder}"
                    repeat with theNote in notes of theFolder
                        set notesList to notesList & name of theNote & linefeed
                    end repeat
                    return notesList
                end tell
            end tell
            '''
        else:
            list_script = f'''
            tell application "Notes"
                tell account "{account}"
                    set notesList to ""
                    repeat with theNote in notes
                        set notesList to notesList & name of theNote & linefeed
                    end repeat
                    return notesList
                end tell
            end tell
            '''
        
        list_result = run_applescript(list_script)
        
        if not list_result['success']:
            return f"❌ Error listing notes: {list_result['error']}"
        
        if not list_result['output']:
            return "✅ No notes found to index"
        
        note_names = [n.strip() for n in list_result['output'].strip().split('\n') if n.strip()]
        
        indexed_count = 0
        failed_count = 0
        total_chunks = 0
        
        for note_name in note_names:
            # Read and index each note
            escaped_name = escape_applescript_string(note_name)
            
            if folder.strip():
                escaped_folder = escape_applescript_string(folder.strip())
                read_script = f'''
                tell application "Notes"
                    tell account "{account}"
                        set foundNote to first note of folder "{escaped_folder}" whose name is "{escaped_name}"
                        return body of foundNote
                    end tell
                end tell
                '''
            else:
                read_script = f'''
                tell application "Notes"
                    tell account "{account}"
                        set foundNote to first note whose name is "{escaped_name}"
                        return body of foundNote
                    end tell
                end tell
                '''
            
            read_result = run_applescript(read_script)
            
            if read_result['success']:
                index_result = rag.index_note(
                    note_name=note_name,
                    note_body=read_result['output'],
                    account=account,
                    folder=folder.strip()
                )
                
                if index_result['success']:
                    indexed_count += 1
                    total_chunks += index_result['chunks_indexed']
                else:
                    failed_count += 1
                    logger.warning(f"Failed to index note '{note_name}': {index_result.get('error')}")
            else:
                failed_count += 1
                logger.warning(f"Failed to read note '{note_name}': {read_result['error']}")
        
        stats = rag.get_stats()
        
        return f"✅ Batch indexing complete\n📊 Indexed: {indexed_count} notes\n❌ Failed: {failed_count} notes\n📝 Total chunks created: {total_chunks}\n📚 Index now contains: {stats.get('total_chunks', 0)} chunks from {stats.get('unique_notes', 0)} notes"
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def remove_note_from_index(note_name: str = "", folder: str = "", account: str = "iCloud") -> str:
    """Remove a note from the RAG index."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.info(f"Removing note from index: {note_name}")
    
    if not note_name.strip():
        return "❌ Error: Note name is required"
    
    try:
        result = rag.delete_note(
            note_name=note_name.strip(),
            account=account,
            folder=folder.strip()
        )
        
        if result['success']:
            if result['chunks_deleted'] > 0:
                return f"✅ Removed '{note_name}' from index\n📊 Chunks removed: {result['chunks_deleted']}\n📚 Index size: {result['collection_size']} chunks"
            else:
                return f"ℹ️ Note '{note_name}' was not in the index"
        else:
            return f"❌ Error removing note: {result.get('error', 'Unknown error')}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def get_rag_stats() -> str:
    """Get statistics about the RAG index."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    try:
        stats = rag.get_stats()
        
        if 'error' in stats:
            return f"❌ Error getting stats: {stats['error']}"
        
        return f"""📊 RAG Index Statistics:
📝 Total chunks: {stats.get('total_chunks', 0)}
📚 Unique notes indexed: {stats.get('unique_notes', 0)}
🗂️ Collection name: {stats.get('collection_name', 'Unknown')}
💾 Storage path: {stats.get('storage_path', 'Unknown')}"""
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def clear_rag_index() -> str:
    """Clear the entire RAG index. WARNING: This cannot be undone!"""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.warning("Clearing RAG index")
    
    try:
        result = rag.reindex_all()
        
        if result['success']:
            return f"✅ {result['message']}\n⚠️ All notes will need to be re-indexed"
        else:
            return f"❌ Error clearing index: {result.get('error', 'Unknown error')}"
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def get_note_full_context(note_name: str = "", folder: str = "", account: str = "iCloud") -> str:
    """Get the full context of a note from RAG (all chunks combined). Useful after finding a relevant note via search."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.info(f"Getting full context for note: {note_name}")
    
    if not note_name.strip():
        return "❌ Error: Note name is required"
    
    try:
        context = rag.get_note_context(
            note_name=note_name.strip(),
            account=account,
            folder=folder.strip()
        )
        
        if context is None:
            return f"❌ Note '{note_name}' not found in RAG index. Try indexing it first with index_note_for_rag."
        
        return f"📖 Full context of '{note_name}':\n\n{context}"
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def find_related_notes(note_name: str = "", account: str = "iCloud", folder: str = "", n_results: int = 5) -> str:
    """Find notes semantically related to a specific note. Uses the note's content to search for similar notes."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.info(f"Finding notes related to: {note_name}")
    
    if not note_name.strip():
        return "❌ Error: Note name is required"
    
    try:
        # Get the note's full context
        context = rag.get_note_context(
            note_name=note_name.strip(),
            account=account,
            folder=folder.strip()
        )
        
        if not context:
            return f"❌ Note '{note_name}' not found in RAG index. Try indexing it first."
        
        # Use the note's content as a search query (first 500 chars for efficiency)
        search_query = context[:500]
        
        # Search for similar notes
        results = rag.search(
            query=search_query,
            n_results=n_results + 1,  # +1 to account for self-match
            account_filter=account if account else None
        )
        
        # Filter out the source note itself
        related = [
            r for r in results 
            if r['note_name'].lower() != note_name.strip().lower()
        ][:n_results]
        
        if not related:
            return f"🔍 No related notes found for '{note_name}'"
        
        # Format results
        output = [f"🔗 Found {len(related)} note(s) related to '{note_name}':\n"]
        
        for i, result in enumerate(related, 1):
            note_info = f"{i}. 📝 {result['note_name']}"
            if result['folder']:
                note_info += f" (in {result['folder']})"
            
            output.append(f"\n{note_info}")
            output.append(f"   Similarity: {result['relevance_score']:.2%}")
            output.append(f"   Preview: {result['content'][:150]}..." if len(result['content']) > 150 else f"   Preview: {result['content']}")
        
        return ''.join(output)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def suggest_notes_for_query(query: str = "", n_results: int = 5, min_relevance: float = 0.6, account: str = "", folder: str = "") -> str:
    """Smart search that suggests notes with relevance filtering. Only returns notes that are reasonably relevant to your query."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.info(f"Suggesting notes for query: {query}")
    
    if not query.strip():
        return "❌ Error: Query is required"
    
    try:
        results = rag.search(
            query=query.strip(),
            n_results=n_results,
            account_filter=account.strip() if account.strip() else None,
            folder_filter=folder.strip() if folder.strip() else None,
            min_relevance=min_relevance
        )
        
        if not results:
            return f"🔍 No notes found with relevance ≥ {min_relevance:.0%} for: '{query}'\n💡 Try lowering the min_relevance threshold or indexing more notes."
        
        # Format as suggestions
        output = [f"💡 {len(results)} suggested note(s) for '{query}' (min relevance: {min_relevance:.0%}):\n"]
        
        for i, result in enumerate(results, 1):
            note_info = f"{i}. 📝 {result['note_name']}"
            if result['folder']:
                note_info += f" (in {result['folder']})"
            
            output.append(f"\n{note_info}")
            output.append(f"   Relevance: {result['relevance_score']:.2%}")
            output.append(f"   Helpful excerpt: {result['content'][:200]}..." if len(result['content']) > 200 else f"   Helpful excerpt: {result['content']}")
        
        output.append(f"\n\n💡 Tip: Use get_note_full_context to read the complete content of any suggested note.")
        
        return ''.join(output)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def get_indexed_topics(account: str = "iCloud") -> str:
    """Get an overview of topics and structure in your indexed notes (accounts, folders, and note counts)."""
    if not RAG_AVAILABLE or rag is None:
        return f"❌ RAG system not available: {RAG_MESSAGE}"
    
    logger.info("Getting indexed topics overview")
    
    try:
        stats = rag.get_stats()
        
        if 'error' in stats:
            return f"❌ Error getting topics: {stats['error']}"
        
        if stats['unique_notes'] == 0:
            return "📚 No notes indexed yet. Use index_note_for_rag or index_all_notes to get started."
        
        output = [f"📚 Indexed Notes Overview\n"]
        output.append(f"\n📊 Statistics:")
        output.append(f"\n  • Total notes indexed: {stats['unique_notes']}")
        output.append(f"\n  • Total searchable chunks: {stats['total_chunks']}")
        output.append(f"\n  • Average chunks per note: {stats['avg_chunks_per_note']}")
        
        if stats['accounts']:
            output.append(f"\n\n👤 Accounts:")
            for acc in stats['accounts']:
                output.append(f"\n  • {acc}")
        
        if stats['folders']:
            output.append(f"\n\n📁 Folders with indexed notes:")
            for fld in stats['folders']:
                folder_display = fld if fld else "(Root/Unfiled)"
                output.append(f"\n  • {folder_display}")
        
        output.append(f"\n\n💾 Storage: {stats['storage_path']}")
        
        return ''.join(output)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"❌ Error: {str(e)}"

# === SERVER STARTUP ===
if __name__ == "__main__":
    logger.info("Starting Apple Notes MCP server...")
    logger.info("This server requires macOS and the Apple Notes app")
    
    if RAG_AVAILABLE:
        logger.info("✅ RAG system enabled")
    else:
        logger.warning(f"⚠️ RAG system disabled: {RAG_MESSAGE}")
    
    try:
        mcp.run(transport='stdio')
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)
