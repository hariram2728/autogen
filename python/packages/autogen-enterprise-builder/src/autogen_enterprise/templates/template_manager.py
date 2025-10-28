"""Template manager for rendering project templates."""

from pathlib import Path
from typing import Any, Dict
from jinja2 import Environment, FileSystemLoader, Template


class TemplateManager:
    """Manages project templates."""
    
    def __init__(self) -> None:
        """Initialize template manager."""
        self.templates_dir = Path(__file__).parent / "files"
        self.env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            trim_blocks=True,
            lstrip_blocks=True,
        )
    
    def render_template(
        self,
        template: str,
        output_dir: Path,
        context: Dict[str, Any],
    ) -> None:
        """Render template to output directory.
        
        Args:
            template: Template name
            output_dir: Output directory
            context: Template context variables
        """
        template_dir = self.templates_dir / template
        
        if not template_dir.exists():
            # Use base template if specific template doesn't exist
            template_dir = self.templates_dir / "base"
        
        # Render all template files
        for template_file in template_dir.rglob("*.j2"):
            relative_path = template_file.relative_to(template_dir)
            output_path = output_dir / str(relative_path).replace(".j2", "")
            
            # Create parent directories
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Render template
            template_obj = self.env.get_template(
                str(template_file.relative_to(self.templates_dir))
            )
            content = template_obj.render(**context)
            
            # Write to file
            output_path.write_text(content)
    
    def get_available_templates(self) -> list[str]:
        """Get list of available templates."""
        if not self.templates_dir.exists():
            return []
        
        return [
            d.name
            for d in self.templates_dir.iterdir()
            if d.is_dir() and not d.name.startswith("_")
        ]
