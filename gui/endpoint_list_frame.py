import customtkinter as ctk
from typing import Callable, Optional
from core.collection import ApiCollection
from gui.add_endpoint_dialog import AddEndpointDialog


class EndpointListFrame(ctk.CTkFrame):
    def __init__(self, parent, on_endpoint_selected: Callable[[str], None]):
        super().__init__(parent)
        
        self.on_endpoint_selected = on_endpoint_selected
        self.collection: Optional[ApiCollection] = None
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        title_label = ctk.CTkLabel(self, text="Endpoints", font=ctk.CTkFont(size=20, weight="bold"))
        title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        self.add_button = ctk.CTkButton(
            self,
            text="+ Add Endpoint",
            command=self._add_endpoint
        )
        self.add_button.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.endpoints_scrollable = ctk.CTkScrollableFrame(self)
        self.endpoints_scrollable.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.endpoints_scrollable.grid_columnconfigure(0, weight=1)
    
    def set_collection(self, collection: ApiCollection) -> None:
        self.collection = collection
        self.refresh()
    
    def refresh(self) -> None:
        for widget in self.endpoints_scrollable.winfo_children():
            widget.destroy()
        
        if not self.collection:
            return
        
        for endpoint in self.collection.endpoints:
            endpoint_frame = ctk.CTkFrame(self.endpoints_scrollable)
            endpoint_frame.grid(sticky="ew", pady=5)
            endpoint_frame.grid_columnconfigure(0, weight=1)
            
            method_color = self._get_method_color(endpoint.method.value)
            
            method_label = ctk.CTkLabel(
                endpoint_frame,
                text=endpoint.method.value,
                width=80,
                fg_color=method_color,
                corner_radius=6
            )
            method_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
            
            name_label = ctk.CTkLabel(
                endpoint_frame,
                text=endpoint.name,
                font=ctk.CTkFont(size=14, weight="bold")
            )
            name_label.grid(row=0, column=1, padx=10, pady=10, sticky="w")
            
            path_label = ctk.CTkLabel(
                endpoint_frame,
                text=endpoint.path,
                text_color="gray70"
            )
            path_label.grid(row=1, column=1, padx=10, pady=(0, 10), sticky="w")
            
            view_button = ctk.CTkButton(
                endpoint_frame,
                text="View",
                width=80,
                command=lambda name=endpoint.name: self._select_endpoint(name)
            )
            view_button.grid(row=0, column=2, rowspan=2, padx=10, pady=10)
            
            delete_button = ctk.CTkButton(
                endpoint_frame,
                text="Delete",
                width=80,
                fg_color="red",
                hover_color="darkred",
                command=lambda name=endpoint.name: self._delete_endpoint(name)
            )
            delete_button.grid(row=0, column=3, rowspan=2, padx=10, pady=10)
    
    def _get_method_color(self, method: str) -> str:
        colors = {
            "GET": "#61affe",
            "POST": "#49cc90",
            "PUT": "#fca130",
            "PATCH": "#50e3c2",
            "DELETE": "#f93e3e",
            "HEAD": "#9012fe",
            "OPTIONS": "#0d5aa7"
        }
        return colors.get(method, "gray")
    
    def _select_endpoint(self, name: str) -> None:
        self.on_endpoint_selected(name)
    
    def _add_endpoint(self) -> None:
        if not self.collection:
            return
        
        dialog = AddEndpointDialog(self, self.collection)
        self.wait_window(dialog)
        self.refresh()
    
    def _delete_endpoint(self, name: str) -> None:
        if not self.collection:
            return
        
        self.collection.remove_endpoint(name)
        self.refresh()
