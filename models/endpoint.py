from dataclasses import dataclass, asdict
from typing import Optional, Any, List, Dict
from enum import Enum


class HttpMethod(Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"


@dataclass
class Header:
    key: str
    value: str
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class QueryParam:
    key: str
    value: str
    required: bool = False
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RequestBody:
    content_type: str
    data: Any
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ApiEndpoint:
    name: str
    method: HttpMethod
    path: str
    base_url: str
    headers: List[Header]
    query_params: List[QueryParam]
    body: Optional[RequestBody]
    description: Optional[str]
    tags: List[str]
    
    def get_full_url(self) -> str:
        url = f"{self.base_url.rstrip('/')}/{self.path.lstrip('/')}"
        if self.query_params:
            params = "&".join([f"{p.key}={p.value}" for p in self.query_params])
            url += f"?{params}"
        return url
    
    def get_curl_command(self) -> str:
        import json
        
        cmd_parts = [f"curl -X {self.method.value}"]
        
        for header in self.headers:
            cmd_parts.append(f"-H '{header.key}: {header.value}'")
        
        if self.body:
            cmd_parts.append(f"-H 'Content-Type: {self.body.content_type}'")
            if self.body.content_type == "application/json":
                cmd_parts.append(f"-d '{json.dumps(self.body.data)}'")
            else:
                cmd_parts.append(f"-d '{self.body.data}'")
        
        cmd_parts.append(f"'{self.get_full_url()}'")
        return " ".join(cmd_parts)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "method": self.method.value,
            "path": self.path,
            "base_url": self.base_url,
            "headers": [h.to_dict() for h in self.headers],
            "query_params": [q.to_dict() for q in self.query_params],
            "body": self.body.to_dict() if self.body else None,
            "description": self.description,
            "tags": self.tags
        }
