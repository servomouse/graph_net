import json
import os

class MainGraph:
    def __init__(self, file_path=None):
        self.file_path = file_path
        # Internal storage follows the Cytoscape "elements" structure
        self.elements = []
        
        if file_path and os.path.exists(file_path):
            self.load_graph(file_path)

    def get_node(self, node_id):
        """
        Retrieves a node by its unique ID. 
        Returns the data dictionary if found, else None.
        """
        for el in self.elements:
            if 'id' in el['data'] and str(el['data']['id']) == str(node_id):
                return el
        return None

    def merge_in(self, subgraph):
        """
        Merges a local subgraph into the main graph.
        Expects subgraph to be a list of elements (nodes/edges).
        """
        for new_el in subgraph:
            # Check if this is a node and if it already exists
            if 'id' in new_el['data']:
                existing = self.get_node(new_el['data']['id'])
                if existing:
                    # Update existing node data with new info (e.g., new parent)
                    existing['data'].update(new_el['data'])
                    continue
            
            # If it's a new node or an edge, append it
            self.elements.append(new_el)

    def save_graph(self, file_path=None):
        """
        Serializes the graph to a JSON file.
        """
        target_path = file_path or self.file_path
        if not target_path:
            raise ValueError("No file path provided for saving.")
            
        with open(target_path, 'w', encoding='utf-8') as f:
            json.dump(self.elements, f, indent=4)

    def load_graph(self, file_path):
        """
        Loads graph data from a JSON file.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.elements = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            self.elements = []
