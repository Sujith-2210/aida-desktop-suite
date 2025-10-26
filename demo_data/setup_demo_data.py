#!/usr/bin/env python3
"""
AIDA Demo Data Setup Script

This script sets up demo data for AIDA Desktop Assistant Suite demonstrations.
It populates the knowledge base with sample data and creates additional demo files.
"""

import sys
import json
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from aida.agents.knowledge_base import KnowledgeBaseAgent
from aida.utils.config import config_manager

def setup_knowledge_base_demo():
    """Set up demo knowledge base entries"""
    print("Setting up Knowledge Base demo data...")
    
    try:
        # Initialize the knowledge base agent
        config = config_manager.get_agent_config("knowledge_agent")
        agent = KnowledgeBaseAgent(config)
        
        # Load sample knowledge data
        knowledge_file = Path(__file__).parent / "knowledge_samples" / "sample_knowledge.json"
        
        if not knowledge_file.exists():
            print(f"❌ Knowledge sample file not found: {knowledge_file}")
            return False
            
        with open(knowledge_file, 'r') as f:
            knowledge_data = json.load(f)
        
        # Add each knowledge entry
        added_count = 0
        for entry in knowledge_data:
            try:
                result = agent.execute_task("add_knowledge_entry", {
                    "question": entry["question"],
                    "answer": entry["answer"],
                    "category": entry["category"],
                    "keywords": entry.get("keywords", [])
                })
                
                if result and hasattr(result, 'success') and result.success:
                    added_count += 1
                    print(f"✅ Added: {entry['question'][:50]}...")
                else:
                    print(f"⚠️ Skipped (may already exist): {entry['question'][:50]}...")
                    
            except Exception as e:
                print(f"❌ Error adding entry: {str(e)}")
        
        print(f"\n✅ Knowledge Base setup complete! Added {added_count} entries.")
        return True
        
    except Exception as e:
        print(f"❌ Error setting up knowledge base: {str(e)}")
        return False

def create_additional_demo_files():
    """Create additional demo files for file organization"""
    print("\nCreating additional demo files...")
    
    demo_dir = Path(__file__).parent / "messy_downloads"
    
    # Create some additional files with different extensions
    additional_files = {
        "presentation.pptx": "# Demo PowerPoint presentation file\nDEMO_PPTX_CONTENT",
        "data_analysis.csv": "Name,Age,Department\nJohn Doe,30,Engineering\nJane Smith,25,Marketing\nBob Johnson,35,Sales",
        "config.json": '{\n  "app_name": "AIDA Demo",\n  "version": "1.0.0",\n  "settings": {\n    "theme": "light",\n    "auto_save": true\n  }\n}',
        "backup.tar.gz": "# Demo TAR.GZ archive file\nDEMO_TARGZ_CONTENT",
        "app.js": "// Demo JavaScript file\nconsole.log('AIDA Demo JavaScript file');\n\nfunction demoFunction() {\n    return 'Hello from AIDA!';\n}",
        "database.sql": "-- Demo SQL file\nCREATE TABLE demo_users (\n    id INTEGER PRIMARY KEY,\n    name TEXT NOT NULL,\n    email TEXT UNIQUE\n);\n\nINSERT INTO demo_users (name, email) VALUES ('Demo User', 'demo@aida.com');",
        "logo.svg": '<?xml version="1.0" encoding="UTF-8"?>\n<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">\n  <circle cx="50" cy="50" r="40" fill="blue"/>\n  <text x="50" y="55" text-anchor="middle" fill="white">AIDA</text>\n</svg>',
        "manual.pdf": "# Demo PDF manual file\n%PDF-1.4 DEMO_MANUAL_CONTENT",
        "song.m4a": "# Demo M4A audio file\nDEMO_M4A_CONTENT",
        "clip.mkv": "# Demo MKV video file\nDEMO_MKV_CONTENT"
    }
    
    created_count = 0
    for filename, content in additional_files.items():
        file_path = demo_dir / filename
        if not file_path.exists():
            try:
                file_path.write_text(content)
                created_count += 1
                print(f"✅ Created: {filename}")
            except Exception as e:
                print(f"❌ Error creating {filename}: {str(e)}")
        else:
            print(f"⚠️ Already exists: {filename}")
    
    print(f"\n✅ Created {created_count} additional demo files.")

def print_demo_instructions():
    """Print instructions for using the demo data"""
    print("\n" + "="*60)
    print("🎉 AIDA DEMO DATA SETUP COMPLETE!")
    print("="*60)
    
    print("\n📁 DEMO DIRECTORIES CREATED:")
    print(f"   • File Organization Demo: {Path(__file__).parent / 'messy_downloads'}")
    print(f"   • Email Classification Demo: {Path(__file__).parent / 'sample_emails'}")
    print(f"   • Knowledge Base Demo: Loaded into AIDA database")
    print(f"   • Organized Output: {Path(__file__).parent / 'organized_output'}")
    
    print("\n🚀 HOW TO USE THE DEMO DATA:")
    
    print("\n1️⃣ DESKTOP AUTOMATION DEMO:")
    print("   • Open AIDA and go to the Desktop tab")
    print("   • Source Directory: Select 'demo_data/messy_downloads'")
    print("   • Target Directory: Select 'demo_data/organized_output'")
    print("   • Click 'Organize Files' to see automatic categorization")
    
    print("\n2️⃣ KNOWLEDGE BASE DEMO:")
    print("   • Go to the Knowledge tab")
    print("   • Try searching for:")
    print("     - 'password reset'")
    print("     - 'vacation policy'")
    print("     - 'office hours'")
    print("     - 'remote work'")
    print("   • Add new knowledge entries to test the system")
    
    print("\n3️⃣ EMAIL SORTING DEMO:")
    print("   • Go to the Email tab")
    print("   • Load emails from: 'demo_data/sample_emails/demo_emails.json'")
    print("   • Click 'Classify Emails' to see ML categorization")
    print("   • View results by category (Work, Personal, Finance, etc.)")
    
    print("\n📊 DEMO DATA STATISTICS:")
    print(f"   • Files for organization: ~25 different file types")
    print(f"   • Sample emails: 12 emails across 5 categories")
    print(f"   • Knowledge entries: 15 Q&A pairs in 6 categories")
    
    print("\n💡 DEMO TIPS:")
    print("   • Use 'Preview' modes to show functionality safely")
    print("   • Demonstrate the search capabilities in Knowledge Base")
    print("   • Show confidence scores in email classification")
    print("   • Highlight the cross-platform file organization")
    
    print("\n" + "="*60)

def main():
    """Main setup function"""
    print("AIDA Desktop Assistant Suite - Demo Data Setup")
    print("=" * 50)
    
    # Setup knowledge base
    kb_success = setup_knowledge_base_demo()
    
    # Create additional demo files
    create_additional_demo_files()
    
    # Print instructions
    print_demo_instructions()
    
    if kb_success:
        print("\n🎉 Demo setup completed successfully!")
        print("You can now run 'python main.py' to start AIDA and use the demo data.")
    else:
        print("\n⚠️ Demo setup completed with some issues.")
        print("The file organization and email demos should still work.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())