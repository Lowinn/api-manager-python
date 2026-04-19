import customtkinter as ctk
from tkinter import messagebox
import pyperclip
from typing import Optional
from models.endpoint import ApiEndpoint


class EndpointDetailFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.endpoint: Optional[ApiEndpoint] = None
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        title_label = ctk.CTkLabel(self, text="Endpoint Details", font=ctk.CTkFont(size=20, weight="bold"))
        title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        self.scrollable_frame = ctk.CTkScrollableFrame(self)
        self.scrollable_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)
        
        self.no_selection_label = ctk.CTkLabel(
            self.scrollable_frame,
            text="Select an endpoint to view details",
            text_color="gray60"
        )
        self.no_selection_label.grid(row=0, column=0, pady=50)
    
    def set_endpoint(self, endpoint: ApiEndpoint) -> None:
        self.endpoint = endpoint
        self._render_endpoint()
    
    def clear(self) -> None:
        self.endpoint = None
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        self.no_selection_label = ctk.CTkLabel(
            self.scrollable_frame,
            text="Select an endpoint to view details",
            text_color="gray60"
        )
        self.no_selection_label.grid(row=0, column=0, pady=50)
    
    def _render_endpoint(self) -> None:
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        if not self.endpoint:
            return
        
        row = 0
        
        name_label = ctk.CTkLabel(
            self.scrollable_frame,
            text=self.endpoint.name,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        name_label.grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        method_color = self._get_method_color(self.endpoint.method.value)
        method_label = ctk.CTkLabel(
            self.scrollable_frame,
            text=self.endpoint.method.value,
            fg_color=method_color,
            corner_radius=6,
            width=100
        )
        method_label.grid(row=row, column=0, sticky="w", pady=(0, 10))
        row += 1
        
        if self.endpoint.description:
            desc_label = ctk.CTkLabel(
                self.scrollable_frame,
                text=self.endpoint.description,
                text_color="gray70",
                wraplength=400
            )
            desc_label.grid(row=row, column=0, sticky="w", pady=(0, 10))
            row += 1
        
        separator = ctk.CTkFrame(self.scrollable_frame, height=2, fg_color="gray30")
        separator.grid(row=row, column=0, sticky="ew", pady=10)
        row += 1
        
        url_section_label = ctk.CTkLabel(
            self.scrollable_frame,
            text="URL",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        url_section_label.grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        url_frame = ctk.CTkFrame(self.scrollable_frame)
        url_frame.grid(row=row, column=0, sticky="ew", pady=(0, 10))
        url_frame.grid_columnconfigure(0, weight=1)
        row += 1
        
        url_textbox = ctk.CTkTextbox(url_frame, height=60, wrap="word")
        url_textbox.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        url_textbox.insert("1.0", self.endpoint.get_full_url())
        url_textbox.configure(state="disabled")
        
        copy_url_button = ctk.CTkButton(
            url_frame,
            text="Copy",
            width=80,
            command=lambda: self._copy_to_clipboard(self.endpoint.get_full_url())
        )
        copy_url_button.grid(row=0, column=1, padx=10, pady=10)
        
        if self.endpoint.headers:
            separator = ctk.CTkFrame(self.scrollable_frame, height=2, fg_color="gray30")
            separator.grid(row=row, column=0, sticky="ew", pady=10)
            row += 1
            
            headers_label = ctk.CTkLabel(
                self.scrollable_frame,
                text="Headers",
                font=ctk.CTkFont(size=14, weight="bold")
            )
            headers_label.grid(row=row, column=0, sticky="w", pady=(0, 5))
            row += 1
            
            headers_textbox = ctk.CTkTextbox(self.scrollable_frame, height=120)
            headers_textbox.grid(row=row, column=0, sticky="ew", pady=(0, 10))
            row += 1
            
            for header in self.endpoint.headers:
                headers_textbox.insert("end", f"{header.key}: {header.value}\n")
            headers_textbox.configure(state="disabled")
        
        if self.endpoint.query_params:
            separator = ctk.CTkFrame(self.scrollable_frame, height=2, fg_color="gray30")
            separator.grid(row=row, column=0, sticky="ew", pady=10)
            row += 1
            
            params_label = ctk.CTkLabel(
                self.scrollable_frame,
                text="Query Parameters",
                font=ctk.CTkFont(size=14, weight="bold")
            )
            params_label.grid(row=row, column=0, sticky="w", pady=(0, 5))
            row += 1
            
            params_textbox = ctk.CTkTextbox(self.scrollable_frame, height=120)
            params_textbox.grid(row=row, column=0, sticky="ew", pady=(0, 10))
            row += 1
            
            for param in self.endpoint.query_params:
                req_text = "[REQUIRED]" if param.required else "[OPTIONAL]"
                params_textbox.insert("end", f"{req_text} {param.key}={param.value}\n")
            params_textbox.configure(state="disabled")
        
        if self.endpoint.body:
            separator = ctk.CTkFrame(self.scrollable_frame, height=2, fg_color="gray30")
            separator.grid(row=row, column=0, sticky="ew", pady=10)
            row += 1
            
            body_label = ctk.CTkLabel(
                self.scrollable_frame,
                text=f"Request Body ({self.endpoint.body.content_type})",
                font=ctk.CTkFont(size=14, weight="bold")
            )
            body_label.grid(row=row, column=0, sticky="w", pady=(0, 5))
            row += 1
            
            import json
            body_textbox = ctk.CTkTextbox(self.scrollable_frame, height=200)
            body_textbox.grid(row=row, column=0, sticky="ew", pady=(0, 10))
            row += 1
            
            if isinstance(self.endpoint.body.data, (dict, list)):
                body_textbox.insert("1.0", json.dumps(self.endpoint.body.data, indent=2))
            else:
                body_textbox.insert("1.0", str(self.endpoint.body.data))
            body_textbox.configure(state="disabled")
        
        separator = ctk.CTkFrame(self.scrollable_frame, height=2, fg_color="gray30")
        separator.grid(row=row, column=0, sticky="ew", pady=10)
        row += 1
        
        curl_label = ctk.CTkLabel(
            self.scrollable_frame,
            text="cURL Command",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        curl_label.grid(row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        curl_frame = ctk.CTkFrame(self.scrollable_frame)
        curl_frame.grid(row=row, column=0, sticky="ew", pady=(0, 10))
        curl_frame.grid_columnconfigure(0, weight=1)
        row += 1
        
        curl_textbox = ctk.CTkTextbox(curl_frame, height=150, wrap="word")
        curl_textbox.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        curl_textbox.insert("1.0", self.endpoint.get_curl_command())
        curl_textbox.configure(state="disabled")
        
        copy_curl_button = ctk.CTkButton(
            curl_frame,
            text="Copy",
            width=80,
            command=lambda: self._copy_to_clipboard(self.endpoint.get_curl_command())
        )
        copy_curl_button.grid(row=0, column=1, padx=10, pady=10)
    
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
    
    def _copy_to_clipboard(self, text: str) -> None:
        try:
            pyperclip.copy(text)
            messagebox.showinfo("Success", "Copied to clipboard")
        except Exception:
            messagebox.showerror("Error", "Failed to copy to clipboard")
