#!/usr/bin/env python3
"""
Populate Knowledge Base with Demo Data

Run this script to add sample knowledge entries to AIDA for demonstration.
Usage: python demo_data/populate_knowledge.py
"""

import sys
import json
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def main():
    """Populate knowledge base with demo data."""
    print("🧠 AIDA Knowledge Base - Demo Data Setup")
    print("=" * 45)
    
    try:
        from aida.agents.knowledge_base import KnowledgeBaseAgent
        from aida.utils.config import KnowledgeAgentConfig
        
        # Initialize agent
        config = KnowledgeAgentConfig()
        agent = KnowledgeBaseAgent("knowledge_base", config.__dict__)
        
        init_result = agent.initialize()
        if not init_result.success:
            print(f"❌ Failed to initialize: {init_result.message}")
            return 1
        
        # Load sample data
        knowledge_file = Path(__file__).parent / "knowledge_samples" / "sample_knowledge.json"
        
        with open(knowledge_file, 'r') as f:
            knowledge_data = json.load(f)
        
        print(f"📚 Adding {len(knowledge_data)} knowledge entries...")
        
        added = 0
        for entry in knowledge_data:
            result = agent.execute("add_entry", 
                                 question=entry["question"],
                                 answer=entry["answer"],
                                 category=entry["category"])
            if result.success:
                added += 1
        
        print(f"✅ Successfully added {added} knowledge entries!")
        print(f"\n🔍 Try searching for:")
        print(f"   • 'password reset'")
        print(f"   • 'vacation policy'")
        print(f"   • 'office hours'")
        print(f"   • 'remote work'")
        
        return 0
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())