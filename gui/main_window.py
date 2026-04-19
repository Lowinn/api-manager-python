import customtkinter as ctk
from typing import Optional
from core.collection import ApiCollection
from gui.collection_frame import CollectionFrame
from gui.endpoint_list_frame import EndpointListFrame
from gui.endpoint_detail_frame import EndpointDetailFrame


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("HTTP API Lister")
        self.geometry("1400x900")
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.collection: Optional[ApiCollection] = None
        
        self._setup_ui()
        self._create_default_collection()
    
    def _setup_ui(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.collection_frame = CollectionFrame(self, self._on_collection_changed)
        self.collection_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.endpoint_list_frame = EndpointListFrame(self, self._on_endpoint_selected)
        self.endpoint_list_frame.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")
        
        self.endpoint_detail_frame = EndpointDetailFrame(self)
        self.endpoint_detail_frame.grid(row=0, column=2, padx=(0, 10), pady=10, sticky="nsew")
    
    def _create_default_collection(self) -> None:
        self.collection = ApiCollection("My API Collection", "https://api.example.com")
        self.collection_frame.set_collection(self.collection)
        self.endpoint_list_frame.set_collection(self.collection)
    
    def _on_collection_changed(self, collection: ApiCollection) -> None:
        self.collection = collection
        self.endpoint_list_frame.set_collection(collection)
        self.endpoint_detail_frame.clear()
    
    def _on_endpoint_selected(self, endpoint_name: str) -> None:
        if self.collection:
            endpoint = self.collection.get_endpoint(endpoint_name)
            if endpoint:
                self.endpoint_detail_frame.set_endpoint(endpoint)
    
    def refresh_endpoint_list(self) -> None:
        if self.collection:
            self.endpoint_list_frame.refresh()
