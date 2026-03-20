import json
import os
import hashlib

class WordGraph:
    def __init__(self, file_path=None):
        self.file_path = file_path
        # Map spelling -> list of node dictionaries
        self.words = {} 
        
        if file_path and os.path.exists(file_path):
            self.load_graph(file_path)

    def _generate_id(self, word_text, definition=""):
        """Generates a simple hash-based ID for a word + definition combo."""
        content = f"{word_text.lower()}_{definition.lower()}"
        return int(hashlib.md5(content.encode()).hexdigest(), 16) % (10**8)

    def get_word(self, spelling):
        """
        Greedy request: 
        If word exists, returns the list of nodes.
        If not, creates a basic entry and returns it in a list.
        """
        spelling_key = spelling.lower()
        if spelling_key not in self.words:
            # Create a default "empty" node for the new word
            new_node = {
                "id": self._generate_id(spelling_key),
                "word": spelling_key,
                "roles": [],
                "variants": [spelling_key],
                "definition": "",
                "relations": {
                    "synonyms": [],
                    "antonyms": [],
                    "specifics": [], # e.g., fruit -> apple
                    "generics": [],  # e.g., apple -> fruit
                    "same_as": []    # identity links
                }
            }
            self.words[spelling_key] = [new_node]
            
        return self.words[spelling_key]

    def get_word_id(self, spelling, index=0):
        """Helper to get the ID of a specific sense of a word."""
        nodes = self.get_word(spelling)
        return nodes[index]["id"]

    def update_word_field(self, spelling, field, value, index=0):
        """Updates a specific field (definition, variants, roles) for a word node."""
        nodes = self.get_word(spelling)
        if field in nodes[index]:
            nodes[index][field] = value

    def link_words(self, word_a, word_b, relation_type, index_a=0, index_b=0):
        """
        Links two word nodes via a specific relationship.
        Example: link_words("apple", "fruit", "generics")
        """
        node_a = self.get_word(word_a)[index_a]
        node_b = self.get_word(word_b)[index_b]
        
        if relation_type in node_a["relations"]:
            # Avoid duplicates
            if node_b["id"] not in node_a["relations"][relation_type]:
                node_a["relations"][relation_type].append(node_b["id"])
                
                # Handle reciprocal links for certain types
                if relation_type == "synonyms":
                    node_b["relations"]["synonyms"].append(node_a["id"])
                elif relation_type == "specifics":
                    node_b["relations"]["generics"].append(node_a["id"])

    def save_graph(self, file_path=None):
        path = file_path or self.file_path
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.words, f, indent=4)

    def load_graph(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            self.words = json.load(f)
