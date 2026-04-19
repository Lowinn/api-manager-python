import customtkinter as ctk
from tkinter import messagebox
import json
from typing import Optional
from core.collection import ApiCollection
from models.endpoint import HttpMethod, Header, QueryParam, RequestBody
from utils.validators import sanitize_input, validate_json_string


class AddEndpointDialog(ctk.CTkToplevel):
    def __init__(self, parent, collection: ApiCollection):
        super().__init__(parent)
        
        self.collection = collection
        
        self.title("Add Endpoint")
        self.geometry("600x800")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        
        title_label = ctk.CTkLabel(self, text="Add New Endpoint", font=ctk.CTkFont(size=20, weight="bold"))
        title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        name_label = ctk.CTkLabel(self, text="Name:")
        name_label.grid(row=1, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.name_entry = ctk.CTkEntry(self, width=560)
        self.name_entry.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        method_label = ctk.CTkLabel(self, text="Method:")
        method_label.grid(row=3, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.method_combo = ctk.CTkComboBox(
            self,
            values=["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"],
            width=560
        )
        self.method_combo.set("GET")
        self.method_combo.grid(row=4, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        path_label = ctk.CTkLabel(self, text="Path:")
        path_label.grid(row=5, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.path_entry = ctk.CTkEntry(self, width=560, placeholder_text="/api/resource")
        self.path_entry.grid(row=6, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        description_label = ctk.CTkLabel(self, text="Description (optional):")
        description_label.grid(row=7, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.description_entry = ctk.CTkEntry(self, width=560)
        self.description_entry.grid(row=8, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        tags_label = ctk.CTkLabel(self, text="Tags (comma-separated, optional):")
        tags_label.grid(row=9, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.tags_entry = ctk.CTkEntry(self, width=560, placeholder_text="users, read")
        self.tags_entry.grid(row=10, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        headers_label = ctk.CTkLabel(self, text="Additional Headers (JSON, optional):")
        headers_label.grid(row=11, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.headers_textbox = ctk.CTkTextbox(self, width=560, height=80)
        self.headers_textbox.insert("1.0", '{"Content-Type": "application/json"}')
        self.headers_textbox.grid(row=12, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        query_params_label = ctk.CTkLabel(self, text="Query Parameters (JSON, optional):")
        query_params_label.grid(row=13, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.query_params_textbox = ctk.CTkTextbox(self, width=560, height=80)
        self.query_params_textbox.insert("1.0", '{"page": "1", "limit": "10"}')
        self.query_params_textbox.grid(row=14, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        body_label = ctk.CTkLabel(self, text="Request Body (JSON, optional):")
        body_label.grid(row=15, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.body_textbox = ctk.CTkTextbox(self, width=560, height=120)
        self.body_textbox.insert("1.0", '{"key": "value"}')
        self.body_textbox.grid(row=16, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.grid(row=17, column=0, padx=20, pady=20, sticky="ew")
        button_frame.grid_columnconfigure((0, 1), weight=1)
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self.destroy,
            fg_color="gray40",
            hover_color="gray50"
        )
        cancel_button.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        
        add_button = ctk.CTkButton(
            button_frame,
            text="Add Endpoint",
            command=self._add_endpoint
        )
        add_button.grid(row=0, column=1, padx=(10, 0), sticky="ew")
    
    def _add_endpoint(self) -> None:
        name = sanitize_input(self.name_entry.get())
        method_str = self.method_combo.get()
        path = sanitize_input(self.path_entry.get())
        description = sanitize_input(self.description_entry.get()) or None
        tags_str = sanitize_input(self.tags_entry.get())
        
        if not name:
            messagebox.showerror("Error", "Endpoint name is required")
            return
        
        if not path:
            messagebox.showerror("Error", "Endpoint path is required")
            return
        
        try:
            method = HttpMethod[method_str]
        except KeyError:
            messagebox.showerror("Error", "Invalid HTTP method")
            return
        
        tags = [tag.strip() for tag in tags_str.split(",") if tag.strip()] if tags_str else []
        
        headers = []
        headers_json = self.headers_textbox.get("1.0", "end").strip()
        if headers_json:
            valid, error = validate_json_string(headers_json)
            if not valid:
                messagebox.showerror("Error", f"Invalid headers JSON: {error}")
                return
            
            headers_dict = json.loads(headers_json)
            for key, value in headers_dict.items():
                headers.append(Header(key, str(value)))
        
        query_params = []
        query_params_json = self.query_params_textbox.get("1.0", "end").strip()
        if query_params_json:
            valid, error = validate_json_string(query_params_json)
            if not valid:
                messagebox.showerror("Error", f"Invalid query parameters JSON: {error}")
                return
            
            query_params_dict = json.loads(query_params_json)
            for key, value in query_params_dict.items():
                query_params.append(QueryParam(key, str(value)))
        
        body = None
        body_json = self.body_textbox.get("1.0", "end").strip()
        if body_json:
            valid, error = validate_json_string(body_json)
            if not valid:
                messagebox.showerror("Error", f"Invalid body JSON: {error}")
                return
            
            body_data = json.loads(body_json)
            body = RequestBody("application/json", body_data)
        
        self.collection.add_endpoint(
            name=name,
            method=method,
            path=path,
            headers=headers,
            query_params=query_params,
            body=body,
            description=description,
            tags=tags
        )
        
        messagebox.showinfo("Success", "Endpoint added successfully")
        self.destroy()
