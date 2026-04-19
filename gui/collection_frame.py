import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import Callable, Optional
from core.collection import ApiCollection
from utils.validators import validate_url, sanitize_input


class CollectionFrame(ctk.CTkFrame):
    def __init__(self, parent, on_collection_changed: Callable[[ApiCollection], None]):
        super().__init__(parent)
        
        self.on_collection_changed = on_collection_changed
        self.collection: Optional[ApiCollection] = None
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        
        title_label = ctk.CTkLabel(self, text="Collection", font=ctk.CTkFont(size=20, weight="bold"))
        title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        self.name_label = ctk.CTkLabel(self, text="Name:")
        self.name_label.grid(row=1, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.name_entry = ctk.CTkEntry(self, width=300)
        self.name_entry.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.base_url_label = ctk.CTkLabel(self, text="Base URL:")
        self.base_url_label.grid(row=3, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.base_url_entry = ctk.CTkEntry(self, width=300)
        self.base_url_entry.grid(row=4, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.update_button = ctk.CTkButton(
            self,
            text="Update Collection",
            command=self._update_collection
        )
        self.update_button.grid(row=5, column=0, padx=20, pady=10, sticky="ew")
        
        separator = ctk.CTkFrame(self, height=2, fg_color="gray30")
        separator.grid(row=6, column=0, padx=20, pady=20, sticky="ew")
        
        self.import_button = ctk.CTkButton(
            self,
            text="Import JSON",
            command=self._import_json
        )
        self.import_button.grid(row=7, column=0, padx=20, pady=5, sticky="ew")
        
        self.export_button = ctk.CTkButton(
            self,
            text="Export JSON",
            command=self._export_json
        )
        self.export_button.grid(row=8, column=0, padx=20, pady=5, sticky="ew")
        
        separator2 = ctk.CTkFrame(self, height=2, fg_color="gray30")
        separator2.grid(row=9, column=0, padx=20, pady=20, sticky="ew")
        
        global_headers_label = ctk.CTkLabel(self, text="Global Headers", font=ctk.CTkFont(size=16, weight="bold"))
        global_headers_label.grid(row=10, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.header_key_entry = ctk.CTkEntry(self, placeholder_text="Header Key", width=300)
        self.header_key_entry.grid(row=11, column=0, padx=20, pady=5, sticky="ew")
        
        self.header_value_entry = ctk.CTkEntry(self, placeholder_text="Header Value", width=300)
        self.header_value_entry.grid(row=12, column=0, padx=20, pady=5, sticky="ew")
        
        self.add_header_button = ctk.CTkButton(
            self,
            text="Add Global Header",
            command=self._add_global_header
        )
        self.add_header_button.grid(row=13, column=0, padx=20, pady=10, sticky="ew")
        
        self.headers_textbox = ctk.CTkTextbox(self, width=300, height=150)
        self.headers_textbox.grid(row=14, column=0, padx=20, pady=10, sticky="nsew")
        self.grid_rowconfigure(14, weight=1)
    
    def set_collection(self, collection: ApiCollection) -> None:
        self.collection = collection
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, collection.name)
        self.base_url_entry.delete(0, "end")
        self.base_url_entry.insert(0, collection.base_url)
        self._refresh_headers_display()
    
    def _update_collection(self) -> None:
        if not self.collection:
            return
        
        name = sanitize_input(self.name_entry.get())
        base_url = sanitize_input(self.base_url_entry.get())
        
        if not name:
            messagebox.showerror("Error", "Collection name cannot be empty")
            return
        
        if not validate_url(base_url):
            messagebox.showerror("Error", "Invalid base URL format")
            return
        
        self.collection.name = name
        self.collection.base_url = base_url
        
        self.on_collection_changed(self.collection)
        messagebox.showinfo("Success", "Collection updated successfully")
    
    def _add_global_header(self) -> None:
        if not self.collection:
            return
        
        key = sanitize_input(self.header_key_entry.get())
        value = sanitize_input(self.header_value_entry.get())
        
        if not key or not value:
            messagebox.showerror("Error", "Header key and value cannot be empty")
            return
        
        self.collection.add_global_header(key, value)
        self.header_key_entry.delete(0, "end")
        self.header_value_entry.delete(0, "end")
        self._refresh_headers_display()
        messagebox.showinfo("Success", "Global header added")
    
    def _refresh_headers_display(self) -> None:
        self.headers_textbox.delete("1.0", "end")
        if self.collection and self.collection.global_headers:
            for header in self.collection.global_headers:
                self.headers_textbox.insert("end", f"{header.key}: {header.value}\n")
    
    def _import_json(self) -> None:
        filepath = filedialog.askopenfilename(
            title="Import Collection",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            if not self.collection:
                self.collection = ApiCollection("", "")
            
            self.collection.import_json(filepath)
            self.set_collection(self.collection)
            self.on_collection_changed(self.collection)
            messagebox.showinfo("Success", "Collection imported successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to import collection: {str(e)}")
    
    def _export_json(self) -> None:
        if not self.collection:
            messagebox.showerror("Error", "No collection to export")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Export Collection",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            self.collection.export_json(filepath)
            messagebox.showinfo("Success", "Collection exported successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export collection: {str(e)}")
