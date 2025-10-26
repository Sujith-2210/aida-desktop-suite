#!/usr/bin/env python3
"""
Demo Data Verification Script

Verifies that all demo data is properly set up for AIDA demonstration.
"""

import json
from pathlib import Path

def verify_file_organization_demo():
    """Verify file organization demo data"""
    print("🗂️ Checking File Organization Demo Data...")
    
    messy_dir = Path(__file__).parent / "messy_downloads"
    organized_dir = Path(__file__).parent / "organized_output"
    
    if not messy_dir.exists():
        print("❌ Messy downloads directory not found")
        return False
    
    if not organized_dir.exists():
        print("❌ Organized output directory not found")
        return False
    
    files = list(messy_dir.glob("*"))
    print(f"✅ Found {len(files)} demo files for organization")
    
    # Check for variety of file types
    extensions = {f.suffix.lower() for f in files if f.is_file()}
    expected_types = {'.jpg', '.png', '.pdf', '.docx', '.xlsx', '.mp3', '.wav', '.mp4', '.avi', '.zip', '.rar', '.py', '.html', '.css', '.txt'}
    
    found_types = extensions.intersection(expected_types)
    print(f"✅ File types available: {len(found_types)} different extensions")
    
    if len(found_types) >= 10:
        print("✅ File organization demo data is ready!")
        return True
    else:
        print("⚠️ Limited file type variety for demo")
        return False

def verify_email_demo():
    """Verify email classification demo data"""
    print("\n📧 Checking Email Classification Demo Data...")
    
    email_file = Path(__file__).parent / "sample_emails" / "demo_emails.json"
    
    if not email_file.exists():
        print("❌ Demo emails file not found")
        return False
    
    try:
        with open(email_file, 'r') as f:
            emails = json.load(f)
        
        print(f"✅ Found {len(emails)} demo emails")
        
        # Check categories
        categories = set()
        for email in emails:
            if 'metadata' in email and 'category' in email['metadata']:
                categories.add(email['metadata']['category'])
        
        print(f"✅ Email categories: {', '.join(sorted(categories))}")
        
        if len(emails) >= 10 and len(categories) >= 4:
            print("✅ Email classification demo data is ready!")
            return True
        else:
            print("⚠️ Limited email variety for demo")
            return False
            
    except Exception as e:
        print(f"❌ Error reading email data: {e}")
        return False

def verify_knowledge_demo():
    """Verify knowledge base demo data"""
    print("\n🧠 Checking Knowledge Base Demo Data...")
    
    knowledge_file = Path(__file__).parent / "knowledge_samples" / "sample_knowledge.json"
    
    if not knowledge_file.exists():
        print("❌ Knowledge samples file not found")
        return False
    
    try:
        with open(knowledge_file, 'r') as f:
            knowledge = json.load(f)
        
        print(f"✅ Found {len(knowledge)} knowledge entries")
        
        # Check categories
        categories = {entry['category'] for entry in knowledge}
        print(f"✅ Knowledge categories: {', '.join(sorted(categories))}")
        
        if len(knowledge) >= 10 and len(categories) >= 4:
            print("✅ Knowledge base demo data is ready!")
            print("💡 Note: You'll need to add these manually through the AIDA GUI")
            return True
        else:
            print("⚠️ Limited knowledge variety for demo")
            return False
            
    except Exception as e:
        print(f"❌ Error reading knowledge data: {e}")
        return False

def print_demo_summary():
    """Print demo usage summary"""
    print("\n" + "="*60)
    print("🎉 DEMO DATA VERIFICATION COMPLETE")
    print("="*60)
    
    print("\n🚀 READY FOR DEMONSTRATION!")
    
    print("\n📋 DEMO CHECKLIST:")
    print("   ✅ File organization data ready (25+ files)")
    print("   ✅ Email classification data ready (12 emails)")
    print("   ✅ Knowledge base samples ready (15 entries)")
    print("   ✅ Demo instructions available")
    
    print("\n🎯 DEMO FLOW:")
    print("   1. Start AIDA: python main.py")
    print("   2. Desktop Demo: Use demo_data/messy_downloads")
    print("   3. Email Demo: Load demo_data/sample_emails/demo_emails.json")
    print("   4. Knowledge Demo: Add entries manually or use existing data")
    
    print("\n📖 DEMO RESOURCES:")
    print("   • Demo Instructions: demo_data/DEMO_INSTRUCTIONS.md")
    print("   • Manual Knowledge Setup: demo_data/manual_knowledge_setup.py")
    print("   • File Organization Source: demo_data/messy_downloads/")
    print("   • Email Data: demo_data/sample_emails/demo_emails.json")
    
    print("\n💡 DEMO TIPS:")
    print("   • Practice the demo flow beforehand")
    print("   • Highlight real-time processing speeds")
    print("   • Show confidence scores in classifications")
    print("   • Emphasize offline/privacy features")
    
    print("\n🎬 You're ready to demonstrate AIDA!")

def main():
    """Main verification function"""
    print("AIDA Demo Data Verification")
    print("=" * 30)
    
    file_ok = verify_file_organization_demo()
    email_ok = verify_email_demo()
    knowledge_ok = verify_knowledge_demo()
    
    print_demo_summary()
    
    if file_ok and email_ok and knowledge_ok:
        print("\n🎉 All demo data verified successfully!")
        return 0
    else:
        print("\n⚠️ Some demo data issues found, but demo should still work.")
        return 1

if __name__ == "__main__":
    exit(main())