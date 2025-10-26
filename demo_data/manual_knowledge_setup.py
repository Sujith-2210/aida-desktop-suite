#!/usr/bin/env python3
"""
Manual Knowledge Base Setup for Demo

This script manually adds demo knowledge entries to AIDA's knowledge base.
Run this after starting AIDA for the first time.
"""

import json
from pathlib import Path

def print_knowledge_entries():
    """Print knowledge entries that can be manually added"""
    
    knowledge_file = Path(__file__).parent / "knowledge_samples" / "sample_knowledge.json"
    
    if not knowledge_file.exists():
        print("❌ Knowledge sample file not found")
        return
    
    with open(knowledge_file, 'r') as f:
        knowledge_data = json.load(f)
    
    print("🧠 MANUAL KNOWLEDGE BASE SETUP")
    print("=" * 50)
    print("Copy and paste these entries into AIDA's Knowledge Base tab:")
    print()
    
    for i, entry in enumerate(knowledge_data[:5], 1):  # Show first 5 entries
        print(f"📝 ENTRY {i}:")
        print(f"Question: {entry['question']}")
        print(f"Answer: {entry['answer']}")
        print(f"Category: {entry['category']}")
        print("-" * 40)
        print()
    
    print(f"💡 TIP: Add these {len(knowledge_data)} entries to demonstrate the knowledge base functionality.")
    print("You can copy-paste them one by one through the AIDA GUI.")

if __name__ == "__main__":
    print_knowledge_entries()