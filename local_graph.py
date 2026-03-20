class LocalGraph:
    def __init__(self, context_id="default"):
        self.context_id = context_id
        # Internal elements list (nodes and edges)
        self.elements = []
        # Fast lookup for word -> id mapping
        self.word_to_id = {}

    def lg_get_id(self, word):
        """Retrieves the ID of a word previously added to this local graph."""
        return self.word_to_id.get(word)

    def lg_add_node(self, word, node_id, role, parent=None):
        """Adds a node and maps the word to the ID for easy lookup."""
        node = {
            "data": {
                "id": str(node_id),
                "label": word,
                "type": role
            }
        }
        if parent:
            node["data"]["parent"] = str(parent)
            
        self.elements.append(node)
        self.word_to_id[word] = str(node_id)
        return node_id

    def lg_remove_node(self, node_id):
        """Removes a node and any associated word mapping."""
        node_id_str = str(node_id)
        self.elements = [el for el in self.elements if el['data'].get('id') != node_id_str]
        
        # Clean up word mapping
        keys_to_remove = [k for k, v in self.word_to_id.items() if v == node_id_str]
        for k in keys_to_remove:
            del self.word_to_id[k]

    def lg_add_link(self, src, dst, desc):
        """Creates an edge between two IDs or compound node IDs."""
        edge = {
            "data": {
                "source": str(src),
                "target": str(dst),
                "label": desc
            }
        }
        self.elements.append(edge)

    def lg_remove_link(self, src, dst, desc):
        """Removes a specific link based on source, target, and description."""
        src_s, dst_s = str(src), str(dst)
        self.elements = [
            el for el in self.elements 
            if not (el['data'].get('source') == src_s and 
                    el['data'].get('target') == dst_s and 
                    el['data'].get('label') == desc)
        ]

    def lg_move_to_parent(self, ids, parent):
        """
        Assigns a list of node IDs to a parent compound node.
        If the parent doesn't exist as a node yet, it creates it.
        """
        parent_id = str(parent)
        
        # Ensure parent exists in the local graph
        if not any(el['data'].get('id') == parent_id for el in self.elements):
            self.elements.append({"data": {"id": parent_id, "label": parent_id}})

        # Update children
        id_strings = [str(i) for i in ids]
        for el in self.elements:
            if 'id' in el['data'] and el['data']['id'] in id_strings:
                el['data']['parent'] = parent_id

    def get_subgraph(self):
        """Returns the current state of the local graph for merging."""
        return self.elements
