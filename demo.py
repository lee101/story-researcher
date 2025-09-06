#!/usr/bin/env python3
"""Demo script showing the research agent and story generators in action"""

import sys
from research_agent import ResearchAgent
from story_generator import FairyTaleGenerator, LOTRStoryGenerator, StoryCache
from benchmark import BenchmarkRunner

def demo_research_agent():
    """Demo the research agent with reasoning chains"""
    print("\n" + "=" * 60)
    print("RESEARCH AGENT DEMO")
    print("=" * 60)
    
    agent = ResearchAgent()
    
    # Demo 1: Research LOTR factions
    print("\n### Demo 1: Researching LOTR Factions ###")
    print("Query: 'Which is the strongest faction in Lord of the Rings?'")
    
    result = agent.research_with_chain(
        initial_query="strongest faction lord of the rings middle earth comparison",
        target_terms=["gondor", "rohan", "elves", "dwarves", "mordor", "isengard"],
        max_steps=4
    )
    
    print("\n[Reasoning Chain]")
    for step in result['reasoning_chain']:
        print(f"\nStep {step['step_number']}: {step['action']}")
        print(f"  Query: {step['query'][:80]}...")
        print(f"  Result: {step['result_summary']}")
        print(f"  Confidence: {step['confidence']:.2f}")
    
    if result['best_result']:
        print("\n[Best Result Found]")
        print(f"Query: {result['best_result']['query']}")
        print(f"Total mentions: {result['best_result']['analysis']['total_mentions']}")
        print(f"Confidence: {result['best_result']['analysis']['confidence']:.2f}")
        
        if result['best_result']['analysis']['snippets']:
            print("\nRelevant snippets:")
            for snippet in result['best_result']['analysis']['snippets'][:3]:
                print(f"  - {snippet[:100]}...")
    
    # Demo 2: Research fairy tale themes
    print("\n\n### Demo 2: Researching Fairy Tale Themes ###")
    print("Query: 'What are the most common themes in fairy tales?'")
    
    result2 = agent.research_with_chain(
        initial_query="common themes fairy tales folklore analysis",
        target_terms=["love", "magic", "transformation", "good vs evil", "journey", "moral"],
        max_steps=3
    )
    
    print(f"\n[Summary] Completed in {len(result2['reasoning_chain'])} steps")
    if result2['best_result']:
        print(f"Best confidence: {result2['best_result']['analysis']['confidence']:.2f}")
        print(f"Key findings: {result2['best_result']['analysis']['total_mentions']} relevant mentions")

def demo_story_generators():
    """Demo the story generators"""
    print("\n" + "=" * 60)
    print("STORY GENERATOR DEMO")
    print("=" * 60)
    
    # Generate a fairy tale
    print("\n### Generating a Fairy Tale ###")
    fairy_gen = FairyTaleGenerator()
    fairy_tale = fairy_gen.generate()
    
    print(f"\nTitle: {fairy_tale.title}")
    print(f"Setting: {fairy_tale.setting}")
    print(f"Characters: {', '.join(fairy_tale.characters)}")
    print("\nStory Preview:")
    print("-" * 40)
    # Print first 3 plot points
    for i, point in enumerate(fairy_tale.plot_points[:3], 1):
        print(f"{i}. {point}")
    print("...")
    
    # Generate a LOTR story
    print("\n### Generating a LOTR-style Story ###")
    lotr_gen = LOTRStoryGenerator()
    lotr_story = lotr_gen.generate()
    
    print(f"\nTitle: {lotr_story.title}")
    print(f"Setting: {lotr_story.setting}")
    print(f"Characters: {', '.join(lotr_story.characters)}")
    print("\nStory Preview:")
    print("-" * 40)
    # Print first 3 plot points
    for i, point in enumerate(lotr_story.plot_points[:3], 1):
        print(f"{i}. {point}")
    print("...")
    
    # Save to cache
    cache = StoryCache()
    fairy_id = cache.save_story(fairy_tale)
    lotr_id = cache.save_story(lotr_story)
    
    print(f"\n[Cache] Stories saved with IDs:")
    print(f"  - Fairy Tale: {fairy_id}")
    print(f"  - LOTR Story: {lotr_id}")

def demo_integrated_workflow():
    """Demo an integrated workflow: research then generate"""
    print("\n" + "=" * 60)
    print("INTEGRATED WORKFLOW DEMO")
    print("=" * 60)
    print("\nResearching popular fairy tale elements, then generating a story...")
    
    # Step 1: Research popular fairy tale elements
    agent = ResearchAgent()
    research = agent.research_with_chain(
        initial_query="most popular fairy tale elements characters magic",
        target_terms=["princess", "dragon", "magic", "castle", "forest", "curse"],
        max_steps=2
    )
    
    print("\n[Research Complete]")
    if research['best_result']:
        print(f"Found {research['best_result']['analysis']['total_mentions']} relevant mentions")
        
        # Extract most mentioned terms
        term_counts = research['best_result']['analysis']['term_counts']
        popular_terms = sorted(term_counts.items(), key=lambda x: x[1], reverse=True)
        
        print("\nMost mentioned elements:")
        for term, count in popular_terms[:3]:
            print(f"  - {term}: {count} mentions")
    
    # Step 2: Generate a story incorporating research findings
    print("\n[Generating Story Based on Research]")
    fairy_gen = FairyTaleGenerator()
    
    # Generate multiple stories and pick the best one
    print("Generating 3 candidate stories...")
    stories = []
    for i in range(3):
        story = fairy_gen.generate()
        stories.append(story)
        print(f"  {i+1}. {story.title}")
    
    # Pick the story with most research terms
    best_story = stories[0]
    best_count = 0
    
    if research['best_result']:
        for story in stories:
            count = sum(1 for term in term_counts.keys() 
                       if term.lower() in story.full_text.lower())
            if count > best_count:
                best_count = count
                best_story = story
    
    print(f"\nSelected: {best_story.title}")
    print(f"(Contains {best_count} researched elements)")
    
    # Save the selected story
    cache = StoryCache()
    story_id = cache.save_story(best_story)
    print(f"Saved as: {story_id}")

def run_quick_benchmark():
    """Run a quick benchmark"""
    print("\n" + "=" * 60)
    print("QUICK BENCHMARK")
    print("=" * 60)
    
    runner = BenchmarkRunner()
    
    print("\nRunning quick benchmark (reduced dataset)...")
    print("This will:")
    print("  - Generate 2 fairy tales")
    print("  - Generate 2 LOTR stories")
    print("  - Test 2 research queries")
    print("  - Measure cache performance")
    
    # Run smaller benchmarks
    runner.story_benchmark.benchmark_fairy_tales(num_stories=2)
    runner.story_benchmark.benchmark_lotr_stories(num_stories=2)
    runner.research_benchmark.benchmark_searches(max_steps=2)
    cache_results = runner.research_benchmark.benchmark_cache_performance()
    
    print("\n[Quick Benchmark Complete]")
    print(f"Cache speedup: {cache_results['speedup_factor']:.2f}x")

def main():
    """Main demo entry point"""
    print("\n" + "=" * 60)
    print("RESEARCH AGENT & STORY GENERATOR DEMO")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "research":
            demo_research_agent()
        elif sys.argv[1] == "stories":
            demo_story_generators()
        elif sys.argv[1] == "integrated":
            demo_integrated_workflow()
        elif sys.argv[1] == "benchmark":
            run_quick_benchmark()
        elif sys.argv[1] == "all":
            demo_research_agent()
            demo_story_generators()
            demo_integrated_workflow()
            run_quick_benchmark()
        else:
            print("Unknown option. Use: research, stories, integrated, benchmark, or all")
    else:
        print("\nUsage: python demo.py [option]")
        print("\nOptions:")
        print("  research   - Demo the research agent with web searches")
        print("  stories    - Demo fairy tale and LOTR story generation")
        print("  integrated - Demo research-informed story generation")
        print("  benchmark  - Run a quick performance benchmark")
        print("  all        - Run all demos")
        print("\nRunning default demo (stories)...")
        demo_story_generators()

if __name__ == "__main__":
    main()