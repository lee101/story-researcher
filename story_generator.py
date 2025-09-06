"""Story Generator for Fairy Tales and LOTR Stories"""

import random
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

@dataclass
class Story:
    """Represents a generated story"""
    title: str
    genre: str
    characters: List[str]
    setting: str
    plot_points: List[str]
    full_text: str
    metadata: Dict[str, Any]

class StoryTemplate:
    """Base class for story templates"""
    
    def __init__(self):
        self.templates = []
        self.characters = []
        self.settings = []
        self.plot_elements = []
    
    def generate_title(self) -> str:
        """Generate a story title"""
        raise NotImplementedError
    
    def generate_plot(self) -> List[str]:
        """Generate plot points"""
        raise NotImplementedError
    
    def assemble_story(self, title: str, characters: List[str], 
                      setting: str, plot_points: List[str]) -> str:
        """Assemble full story text"""
        story_parts = [
            f"# {title}\n",
            f"\nSetting: {setting}\n",
            f"Characters: {', '.join(characters)}\n",
            "\n---\n\n"
        ]
        
        for i, point in enumerate(plot_points, 1):
            story_parts.append(f"**Part {i}:** {point}\n\n")
        
        return ''.join(story_parts)

class FairyTaleGenerator(StoryTemplate):
    """Generator for classic fairy tales"""
    
    def __init__(self):
        super().__init__()
        
        self.characters = [
            ["princess", "prince", "dragon", "wizard"],
            ["peasant girl", "fairy godmother", "evil stepmother", "prince"],
            ["young boy", "giant", "magic beans seller", "golden goose"],
            ["woodcutter", "wolf", "grandmother", "huntsman"],
            ["miller's daughter", "mysterious dwarf", "greedy king"],
            ["brave knight", "enchanted princess", "evil sorcerer", "talking horse"],
            ["poor fisherman", "magic fish", "greedy wife"],
            ["youngest son", "wise old woman", "three challenges", "magical creature"]
        ]
        
        self.settings = [
            "a kingdom far, far away",
            "an enchanted forest",
            "a small village at the edge of dark woods",
            "a magnificent castle on a mountain",
            "a humble cottage by the sea",
            "a mystical island shrouded in mist",
            "the depths of an ancient forest",
            "a prosperous merchant town"
        ]
        
        self.plot_templates = [
            [
                "Once upon a time, {character1} lived in {setting}.",
                "{character1} encountered {character2} who gave them a quest.",
                "Three challenges stood in their way: {challenge1}, {challenge2}, and {challenge3}.",
                "With cleverness and courage, {character1} overcame each challenge.",
                "In the end, {character1} {resolution} and lived happily ever after."
            ],
            [
                "In {setting}, there lived {character1} who dreamed of adventure.",
                "One day, {character2} appeared with a terrible curse.",
                "{character1} had to find {magical_item} before the next full moon.",
                "The journey was perilous, but {character3} provided unexpected help.",
                "The curse was broken, and {character1} learned that {moral}."
            ],
            [
                "Long ago in {setting}, {character1} discovered a secret.",
                "This secret led them to meet {character2}, who was not what they seemed.",
                "Together they faced {character3}, who sought to {evil_plan}.",
                "Through trials and tribulations, true friendship emerged.",
                "The kingdom was saved, and {character1} became {new_role}."
            ]
        ]
        
        self.challenges = [
            "crossing the river of forgetfulness",
            "solving the sphinx's riddle",
            "finding the golden apple",
            "defeating the shadow beast",
            "breaking the mirror of illusions",
            "climbing the glass mountain"
        ]
        
        self.magical_items = [
            "the crystal of eternal light",
            "the sword of truth",
            "the cloak of invisibility",
            "the ring of three wishes",
            "the compass that points to heart's desire",
            "the book of all knowledge"
        ]
        
        self.morals = [
            "kindness is the greatest magic",
            "true wealth comes from within",
            "courage can overcome any obstacle",
            "honesty is always the best path",
            "love conquers all",
            "wisdom is greater than strength"
        ]
    
    def generate_title(self) -> str:
        """Generate a fairy tale title"""
        templates = [
            "The {adjective} {noun}",
            "{character} and the {magical_thing}",
            "The Tale of {character}",
            "The {number} {creatures}",
            "The {adjective} {place}"
        ]
        
        adjectives = ["Enchanted", "Golden", "Silver", "Crystal", "Magical", "Lost", "Forgotten"]
        nouns = ["Forest", "Kingdom", "Castle", "Dragon", "Princess", "Spell", "Quest"]
        magical_things = ["Magic Mirror", "Wishing Well", "Dancing Shoes", "Singing Sword"]
        numbers = ["Three", "Seven", "Twelve"]
        creatures = ["Swans", "Brothers", "Wishes", "Ravens", "Princesses"]
        places = ["Tower", "Garden", "Mountain", "Lake"]
        
        template = random.choice(templates)
        
        return template.format(
            adjective=random.choice(adjectives),
            noun=random.choice(nouns),
            character=random.choice(["The Brave Tailor", "Princess Rose", "Jack"]),
            magical_thing=random.choice(magical_things),
            number=random.choice(numbers),
            creatures=random.choice(creatures),
            place=random.choice(places)
        )
    
    def generate_plot(self) -> List[str]:
        """Generate fairy tale plot points"""
        template = random.choice(self.plot_templates)
        characters = random.choice(self.characters)
        setting = random.choice(self.settings)
        
        plot_points = []
        for point_template in template:
            point = point_template.format(
                character1=characters[0],
                character2=characters[1] if len(characters) > 1 else "a mysterious stranger",
                character3=characters[2] if len(characters) > 2 else "an unexpected ally",
                setting=setting,
                challenge1=random.choice(self.challenges),
                challenge2=random.choice(self.challenges),
                challenge3=random.choice(self.challenges),
                magical_item=random.choice(self.magical_items),
                moral=random.choice(self.morals),
                resolution="found true love" if "prince" in point_template else "discovered their true destiny",
                evil_plan="steal all the kingdom's magic",
                new_role="the wisest ruler the kingdom had ever known"
            )
            plot_points.append(point)
        
        return plot_points
    
    def generate(self) -> Story:
        """Generate a complete fairy tale"""
        title = self.generate_title()
        characters = random.choice(self.characters)
        setting = random.choice(self.settings)
        plot_points = self.generate_plot()
        
        full_text = self.assemble_story(title, characters, setting, plot_points)
        
        return Story(
            title=title,
            genre="fairy_tale",
            characters=characters,
            setting=setting,
            plot_points=plot_points,
            full_text=full_text,
            metadata={
                "generated_at": datetime.now().isoformat(),
                "generator": "FairyTaleGenerator",
                "version": "1.0"
            }
        )

class LOTRStoryGenerator(StoryTemplate):
    """Generator for Lord of the Rings style stories"""
    
    def __init__(self):
        super().__init__()
        
        self.races = ["Elves", "Dwarves", "Men", "Hobbits", "Ents", "Eagles"]
        
        self.characters = [
            ["a young Hobbit", "a wise Wizard", "a brave Ranger", "an Elven prince"],
            ["a Dwarf warrior", "an Elf maiden", "a Gondorian captain", "a Rohirrim rider"],
            ["a curious Took", "a loyal Brandybuck", "a Grey Wizard", "a lost king"],
            ["an ancient Ent", "a Hobbit gardener", "a Dúnedain ranger", "a Rivendell scholar"],
            ["a Mirkwood scout", "a Lonely Mountain dwarf", "a Shire farmer", "an Istari wizard"]
        ]
        
        self.settings = [
            "the rolling hills of the Shire",
            "the ancient halls of Rivendell",
            "the golden woods of Lothlórien",
            "the mighty fortress of Minas Tirith",
            "the horse-lords' city of Edoras",
            "the dark paths of Mirkwood",
            "the Lonely Mountain's vast halls",
            "the Grey Havens by the sea",
            "the Dead Marshes",
            "the ruins of Osgiliath"
        ]
        
        self.artifacts = [
            "a forgotten Palantír",
            "an ancient Elven blade",
            "a lost Dwarven ring",
            "mithril armor",
            "an Ent-draught vessel",
            "a horn of Gondor",
            "a star-glass of Eärendil",
            "a map to hidden treasure"
        ]
        
        self.enemies = [
            "orcs from the Misty Mountains",
            "wargs and their riders",
            "a Nazgûl searching the lands",
            "corrupted men from the East",
            "giant spiders from dark forests",
            "a Balrog awakened from slumber",
            "trolls from the Ettenmoors",
            "the dark forces of Mordor"
        ]
        
        self.themes = [
            "the struggle between good and evil",
            "the burden of power",
            "the passing of ages",
            "unlikely friendships",
            "the smallest person making the biggest difference",
            "the corruption of power",
            "hope in darkness",
            "the return of the king"
        ]
        
        self.plot_templates = [
            [
                "In {setting}, {character1} discovered {artifact}.",
                "{character2} warned that {enemy} sought this very item.",
                "A fellowship formed with {character3} and {character4} to protect it.",
                "They journeyed through {location2}, facing {challenge}.",
                "In the end, {resolution}, proving that {theme}."
            ],
            [
                "When {enemy} threatened {setting}, {character1} answered the call.",
                "Guided by {character2}, they sought aid from {allied_race}.",
                "The path led through {location2}, where {character3} joined their quest.",
                "An ancient evil stirred, testing their resolve.",
                "Through sacrifice and courage, {resolution}, showing {theme}."
            ],
            [
                "Ages ago, {artifact} was lost in {setting}.",
                "{character1} and {character2} embarked on a quest to find it.",
                "They discovered that {enemy} also sought this power.",
                "{character3} revealed ancient lore that changed everything.",
                "The quest ended with {resolution}, teaching that {theme}."
            ]
        ]
    
    def generate_title(self) -> str:
        """Generate a LOTR-style title"""
        templates = [
            "The {noun} of {place}",
            "The Tale of {character} the {adjective}",
            "The {number} {beings}",
            "The Quest for {artifact}",
            "The Battle of {location}",
            "The Return to {place}",
            "The Last {noun}",
            "The {adjective} Alliance"
        ]
        
        nouns = ["Shadow", "Light", "Ring", "Sword", "Crown", "Stone", "Tree", "Tower"]
        places = ["Gondor", "Rohan", "Rivendell", "the Shire", "Mirkwood", "Erebor"]
        adjectives = ["Grey", "White", "Lost", "Forgotten", "Ancient", "Brave", "Wise"]
        numbers = ["Three", "Seven", "Nine", "Last"]
        beings = ["Hunters", "Walkers", "Guardians", "Riders"]
        artifacts = ["the Silmaril", "the Palantír", "Andúril", "the Arkenstone"]
        locations = ["Five Armies", "Pelennor Fields", "Helm's Deep", "the Black Gate"]
        
        template = random.choice(templates)
        
        return template.format(
            noun=random.choice(nouns),
            place=random.choice(places),
            character=random.choice(["Strider", "Gandalf", "Thorin", "Elrond"]),
            adjective=random.choice(adjectives),
            number=random.choice(numbers),
            beings=random.choice(beings),
            artifact=random.choice(artifacts),
            location=random.choice(locations)
        )
    
    def generate_plot(self) -> List[str]:
        """Generate LOTR-style plot points"""
        template = random.choice(self.plot_templates)
        characters = random.choice(self.characters)
        setting = random.choice(self.settings)
        
        plot_points = []
        for point_template in template:
            point = point_template.format(
                character1=characters[0],
                character2=characters[1] if len(characters) > 1 else "a mysterious wanderer",
                character3=characters[2] if len(characters) > 2 else "an unexpected ally",
                character4=characters[3] if len(characters) > 3 else "a brave warrior",
                setting=setting,
                location2=random.choice(self.settings),
                artifact=random.choice(self.artifacts),
                enemy=random.choice(self.enemies),
                allied_race=random.choice(self.races),
                challenge="ancient magic and dark creatures",
                resolution="peace returned to Middle-earth",
                theme=random.choice(self.themes)
            )
            plot_points.append(point)
        
        return plot_points
    
    def generate(self) -> Story:
        """Generate a complete LOTR-style story"""
        title = self.generate_title()
        characters = random.choice(self.characters)
        setting = random.choice(self.settings)
        plot_points = self.generate_plot()
        
        full_text = self.assemble_story(title, characters, setting, plot_points)
        
        return Story(
            title=title,
            genre="lotr",
            characters=characters,
            setting=setting,
            plot_points=plot_points,
            full_text=full_text,
            metadata={
                "generated_at": datetime.now().isoformat(),
                "generator": "LOTRStoryGenerator",
                "version": "1.0",
                "inspiration": "J.R.R. Tolkien's Middle-earth"
            }
        )

class StoryCache:
    """Cache for generated stories"""
    
    def __init__(self, cache_dir: str = ".cache/stories"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.cache_dir / "story_index.json"
        self._load_index()
    
    def _load_index(self):
        """Load story index"""
        if self.index_file.exists():
            with open(self.index_file, 'r') as f:
                self.index = json.load(f)
        else:
            self.index = {}
    
    def _save_index(self):
        """Save story index"""
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)
    
    def save_story(self, story: Story) -> str:
        """Save a story to cache"""
        # Generate unique ID
        story_id = f"{story.genre}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        story_file = self.cache_dir / f"{story_id}.md"
        
        # Save story text
        story_file.write_text(story.full_text)
        
        # Update index
        self.index[story_id] = {
            'title': story.title,
            'genre': story.genre,
            'generated_at': story.metadata['generated_at'],
            'file': str(story_file),
            'characters': story.characters,
            'setting': story.setting
        }
        self._save_index()
        
        return story_id
    
    def get_story(self, story_id: str) -> Optional[str]:
        """Retrieve a story by ID"""
        if story_id in self.index:
            story_file = Path(self.index[story_id]['file'])
            if story_file.exists():
                return story_file.read_text()
        return None
    
    def list_stories(self, genre: Optional[str] = None) -> List[Dict]:
        """List all cached stories"""
        stories = []
        for story_id, info in self.index.items():
            if genre is None or info['genre'] == genre:
                stories.append({
                    'id': story_id,
                    'title': info['title'],
                    'genre': info['genre'],
                    'generated_at': info['generated_at']
                })
        return sorted(stories, key=lambda x: x['generated_at'], reverse=True)

if __name__ == "__main__":
    # Example usage
    print("=== Fairy Tale Generator Demo ===\n")
    fairy_gen = FairyTaleGenerator()
    fairy_tale = fairy_gen.generate()
    print(fairy_tale.full_text)
    
    print("\n=== LOTR Story Generator Demo ===\n")
    lotr_gen = LOTRStoryGenerator()
    lotr_story = lotr_gen.generate()
    print(lotr_story.full_text)
    
    # Save to cache
    cache = StoryCache()
    fairy_id = cache.save_story(fairy_tale)
    lotr_id = cache.save_story(lotr_story)
    
    print(f"\nStories saved with IDs: {fairy_id}, {lotr_id}")
    print("\nAll cached stories:")
    for story in cache.list_stories():
        print(f"  - [{story['genre']}] {story['title']} ({story['id']})")