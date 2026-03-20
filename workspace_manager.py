from local_graph import LocalGraph

class WorkspaceManager:
    def __init__(self, main_graph):
        self.workspaces = {}  # name -> LocalGraph object
        self.current_name = None
        self.completed_names = set()
        self.main_graph = main_graph

    def lg_ctrl_create(self, name):
        """Creates a new workspace and sets it as current."""
        if name not in self.workspaces:
            self.workspaces[name] = LocalGraph(name)
        self.current_name = name
        return self.workspaces[name]

    def lg_ctrl_switch_to(self, name):
        """Switches the active focus to an existing workspace."""
        if name in self.workspaces:
            self.current_name = name
        else:
            # Fallback: create it if it doesn't exist
            self.lg_ctrl_create(name)

    def lg_ctrl_complete(self):
        """Marks the current active workspace for archival."""
        if self.current_name:
            self.completed_names.add(self.current_name)

    @property
    def current(self):
        """Returns the LocalGraph object currently in focus."""
        if not self.current_name:
            return None
        return self.workspaces.get(self.current_name)

    def sleep_phase(self):
        """
        The maintenance phase: 
        1. Merges ALL active workspaces into Main Graph.
        2. Purges workspaces marked as 'complete'.
        """
        for name, lg in self.workspaces.items():
            # Merge the current state of every LG into the Main Graph
            subgraph = lg.get_subgraph()
            self.main_graph.merge_in(subgraph)
        
        # Remove the completed ones from the active pile
        for name in self.completed_names:
            if name in self.workspaces:
                del self.workspaces[name]
        
        self.completed_names.clear()
        # Reset focus if the current workspace was deleted
        if self.current_name not in self.workspaces:
            self.current_name = None

        # Save the main graph state to disk
        self.main_graph.save_graph()
