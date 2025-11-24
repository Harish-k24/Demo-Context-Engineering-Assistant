"""
Index Management Utility
Provides commands to view stats, clean up temporary content, and manage the FAISS index
"""
import sys
from vector.faiss_store import (
    get_index_stats, 
    cleanup_temporary_content, 
    clear_temporary_only,
    clear_index,
    ensure_index
)

def show_stats():
    """Display index statistics"""
    stats = get_index_stats()
    print("\n" + "="*60)
    print("📊 FAISS Index Statistics")
    print("="*60)
    print(f"Total vectors:      {stats['total_vectors']}")
    print(f"Permanent chunks:   {stats['permanent_chunks']}")
    print(f"Temporary chunks:   {stats['temporary_chunks']}")
    print("\nSources breakdown:")
    for source, count in sorted(stats['sources'].items()):
        print(f"  {source:20s}: {count:5d} chunks")
    print("="*60 + "\n")

def cleanup_old(days=7):
    """Clean up temporary content older than specified days"""
    print(f"\n🧹 Cleaning up temporary content older than {days} days...")
    removed = cleanup_temporary_content(max_age_days=days)
    print(f"✅ Removed {removed} chunks\n")
    show_stats()

def clear_all_temporary():
    """Clear all temporary auto-indexed content"""
    print("\n🧹 Clearing ALL temporary content...")
    removed = clear_temporary_only()
    print(f"✅ Marked {removed} chunks for removal\n")
    show_stats()

def clear_all():
    """Clear entire index"""
    confirm = input("\n⚠️  This will DELETE the entire index. Are you sure? (yes/no): ")
    if confirm.lower() == 'yes':
        clear_index()
        print("✅ Index cleared\n")
        show_stats()
    else:
        print("❌ Cancelled\n")

def show_help():
    """Display help information"""
    print("""
╔════════════════════════════════════════════════════════════════╗
║          📚 FAISS Index Management Utility                     ║
╚════════════════════════════════════════════════════════════════╝

Usage: python manage_index.py <command> [options]

Commands:
  stats                  - Show index statistics
  cleanup [days]         - Remove temporary content older than N days (default: 7)
  clear-temp            - Remove ALL temporary auto-indexed content
  clear-all             - Clear entire index (requires confirmation)
  help                  - Show this help message

Examples:
  python manage_index.py stats
  python manage_index.py cleanup 14
  python manage_index.py clear-temp

About Temporary Content:
  When a query has poor results, the system automatically fetches arXiv
  papers and temporarily indexes them. This content is marked as "temporary"
  and can be cleaned up to keep your index lean and focused on permanent data.

Settings (in .env):
  ENABLE_ARXIV_AUTO_INDEX=true   - Enable/disable auto-indexing
  ARXIV_AUTO_INDEX_TTL=7         - Auto-cleanup after N days

═══════════════════════════════════════════════════════════════════
""")

if __name__ == "__main__":
    # Ensure index is loaded
    ensure_index()
    
    if len(sys.argv) < 2:
        show_help()
        sys.exit(0)
    
    command = sys.argv[1].lower()
    
    if command == "stats":
        show_stats()
    
    elif command == "cleanup":
        days = int(sys.argv[2]) if len(sys.argv) > 2 else 7
        cleanup_old(days)
    
    elif command == "clear-temp":
        clear_all_temporary()
    
    elif command == "clear-all":
        clear_all()
    
    elif command == "help":
        show_help()
    
    else:
        print(f"❌ Unknown command: {command}")
        print("Run 'python manage_index.py help' for usage information")
        sys.exit(1)
