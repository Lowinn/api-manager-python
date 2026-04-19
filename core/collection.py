import json
from typing import List, Optional, Dict, Any
from models.endpoint import ApiEndpoint, Header, QueryParam, RequestBody, HttpMethod


class ApiCollection:
    def __init__(self, name: str, base_url: str):
        self.name = name
        self.base_url = base_url
        self.endpoints: List[ApiEndpoint] = []
        self.global_headers: List[Header] = []
    
    def add_global_header(self, key: str, value: str, description: Optional[str] = None) -> None:
        self.global_headers.append(Header(key, value, description))
    
    def remove_global_header(self, key: str) -> bool:
        initial_length = len(self.global_headers)
        self.global_headers = [h for h in self.global_headers if h.key != key]
        return len(self.global_headers) < initial_length
    
    def add_endpoint(
        self,
        name: str,
        method: HttpMethod,
        path: str,
        headers: Optional[List[Header]] = None,
        query_params: Optional[List[QueryParam]] = None,
        body: Optional[RequestBody] = None,
        description: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> None:
        all_headers = self.global_headers.copy()
        if headers:
            all_headers.extend(headers)
        
        endpoint = ApiEndpoint(
            name=name,
            method=method,
            path=path,
            base_url=self.base_url,
            headers=all_headers,
            query_params=query_params or [],
            body=body,
            description=description,
            tags=tags or []
        )
        self.endpoints.append(endpoint)
    
    def remove_endpoint(self, name: str) -> bool:
        initial_length = len(self.endpoints)
        self.endpoints = [e for e in self.endpoints if e.name != name]
        return len(self.endpoints) < initial_length
    
    def list_endpoints(self, tag_filter: Optional[str] = None) -> List[ApiEndpoint]:
        if tag_filter:
            return [e for e in self.endpoints if tag_filter in e.tags]
        return self.endpoints
    
    def get_endpoint(self, name: str) -> Optional[ApiEndpoint]:
        for endpoint in self.endpoints:
            if endpoint.name == name:
                return endpoint
        return None
    
    def export_json(self, filepath: str) -> None:
        data = {
            "name": self.name,
            "base_url": self.base_url,
            "global_headers": [h.to_dict() for h in self.global_headers],
            "endpoints": [e.to_dict() for e in self.endpoints]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def import_json(self, filepath: str) -> None:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.name = data["name"]
        self.base_url = data["base_url"]
        self.global_headers = [Header(**h) for h in data.get("global_headers", [])]
        
        self.endpoints = []
        for ep_data in data.get("endpoints", []):
            headers = [Header(**h) for h in ep_data.get("headers", [])]
            query_params = [QueryParam(**q) for q in ep_data.get("query_params", [])]
            body = RequestBody(**ep_data["body"]) if ep_data.get("body") else None
            
            endpoint = ApiEndpoint(
                name=ep_data["name"],
                method=HttpMethod(ep_data["method"]),
                path=ep_data["path"],
                base_url=self.base_url,
                headers=headers,
                query_params=query_params,
                body=body,
                description=ep_data.get("description"),
                tags=ep_data.get("tags", [])
            )
            self.endpoints.append(endpoint)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "base_url": self.base_url,
            "global_headers": [h.to_dict() for h in self.global_headers],
            "endpoints": [e.to_dict() for e in self.endpoints]
        }
