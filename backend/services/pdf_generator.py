"""
PDF Roadmap Generator
Creates personalized career roadmap PDFs
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib import colors
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from loguru import logger

from config import get_settings

settings = get_settings()


class RoadmapGenerator:
    """Generate career roadmap PDFs."""
    
    def __init__(self):
        """Initialize PDF generator."""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Set up custom paragraph styles."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=HexColor('#2C3E50'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=HexColor('#34495E'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Section style
        self.styles.add(ParagraphStyle(
            name='Section',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=HexColor('#3498DB'),
            spaceAfter=10,
            spaceBefore=15,
            fontName='Helvetica-Bold'
        ))
    
    def generate_roadmap(
        self,
        student_data: Dict,
        roadmap_data: Dict,
        output_path: str
    ) -> str:
        """
        Generate career roadmap PDF.
        
        Args:
            student_data: Student profile information
            roadmap_data: Career roadmap details
            output_path: Output file path
            
        Returns:
            Path to generated PDF
        """
        try:
            # Ensure output directory exists
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Create PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build content
            story = []
            
            # Header
            story.extend(self._build_header(student_data, roadmap_data))
            
            # Executive Summary
            story.extend(self._build_summary(student_data, roadmap_data))
            
            # Current Profile
            story.extend(self._build_current_profile(student_data))
            
            # Career Goal
            story.extend(self._build_career_goal(roadmap_data))
            
            # Timeline & Milestones
            story.extend(self._build_milestones(roadmap_data))
            
            # Skills Development
            story.extend(self._build_skills_section(roadmap_data))
            
            # Learning Resources
            story.extend(self._build_resources(roadmap_data))
            
            # Projects
            story.extend(self._build_projects(roadmap_data))
            
            # Footer
            story.extend(self._build_footer())
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"Career roadmap PDF generated: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"PDF generation error: {e}")
            raise
    
    def _build_header(self, student_data: Dict, roadmap_data: Dict) -> List:
        """Build PDF header."""
        elements = []
        
        # Title
        title = Paragraph(
            "Career Roadmap by Acharya",
            self.styles['CustomTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.2 * inch))
        
        # Student info
        student_info = f"""
        <b>Prepared for:</b> {student_data.get('name', 'Student')}<br/>
        <b>Date:</b> {datetime.now().strftime('%B %d, %Y')}<br/>
        <b>Career Goal:</b> {roadmap_data.get('career_goal', 'Not specified')}
        """
        elements.append(Paragraph(student_info, self.styles['Normal']))
        elements.append(Spacer(1, 0.3 * inch))
        
        return elements
    
    def _build_summary(self, student_data: Dict, roadmap_data: Dict) -> List:
        """Build executive summary."""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['CustomSubtitle']))
        
        summary_text = f"""
        This personalized career roadmap is designed to guide you from your current position 
        as a {roadmap_data.get('current_level', 'student')} to your goal of becoming a 
        {roadmap_data.get('career_goal', 'professional')}. The roadmap spans approximately 
        {roadmap_data.get('timeline_months', 12)} months and includes specific milestones, 
        skill development areas, learning resources, and practical projects.
        """
        
        elements.append(Paragraph(summary_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.3 * inch))
        
        return elements
    
    def _build_current_profile(self, student_data: Dict) -> List:
        """Build current profile section."""
        elements = []
        
        elements.append(Paragraph("Your Current Profile", self.styles['CustomSubtitle']))
        
        # Skills table
        skills = student_data.get('skills', {})
        if skills:
            elements.append(Paragraph("Skills:", self.styles['Section']))
            
            skill_data = [["Category", "Skills"]]
            for category, skill_list in skills.items():
                if skill_list:
                    skill_data.append([
                        category.replace('_', ' ').title(),
                        ", ".join(skill_list)
                    ])
            
            skill_table = Table(skill_data, colWidths=[2*inch, 4*inch])
            skill_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#3498DB')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), HexColor('#ECF0F1')),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ]))
            
            elements.append(skill_table)
            elements.append(Spacer(1, 0.2 * inch))
        
        # Interests
        interests = student_data.get('interests', [])
        if interests:
            elements.append(Paragraph("Interests:", self.styles['Section']))
            interest_text = ", ".join(interests)
            elements.append(Paragraph(interest_text, self.styles['BodyText']))
            elements.append(Spacer(1, 0.2 * inch))
        
        return elements
    
    def _build_career_goal(self, roadmap_data: Dict) -> List:
        """Build career goal section."""
        elements = []
        
        elements.append(Paragraph("Career Goal", self.styles['CustomSubtitle']))
        
        goal_text = f"""
        <b>Target Role:</b> {roadmap_data.get('career_goal', 'Not specified')}<br/>
        <b>Timeline:</b> {roadmap_data.get('timeline_months', 12)} months<br/>
        <b>Target Level:</b> {roadmap_data.get('target_level', 'Entry Level')}
        """
        
        elements.append(Paragraph(goal_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.3 * inch))
        
        return elements
    
    def _build_milestones(self, roadmap_data: Dict) -> List:
        """Build milestones timeline."""
        elements = []
        
        elements.append(Paragraph("Timeline & Milestones", self.styles['CustomSubtitle']))
        
        milestones = roadmap_data.get('milestones', [])
        
        if milestones:
            milestone_data = [["Month", "Milestone", "Key Deliverables"]]
            
            for milestone in milestones:
                milestone_data.append([
                    str(milestone.get('month', '')),
                    milestone.get('title', ''),
                    milestone.get('deliverables', '')
                ])
            
            milestone_table = Table(
                milestone_data,
                colWidths=[0.8*inch, 2.2*inch, 3*inch]
            )
            milestone_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#E74C3C')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), HexColor('#FADBD8')),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#FADBD8'), colors.white])
            ]))
            
            elements.append(milestone_table)
        else:
            elements.append(Paragraph(
                "Custom milestones will be defined based on your progress.",
                self.styles['BodyText']
            ))
        
        elements.append(Spacer(1, 0.3 * inch))
        
        return elements
    
    def _build_skills_section(self, roadmap_data: Dict) -> List:
        """Build skills development section."""
        elements = []
        
        elements.append(Paragraph("Skills Development Plan", self.styles['CustomSubtitle']))
        
        skills_text = """
        Focus on developing both technical and soft skills relevant to your target role.
        Prioritize skills marked as 'Required' before moving to 'Nice-to-have' skills.
        """
        
        elements.append(Paragraph(skills_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.2 * inch))
        
        return elements
    
    def _build_resources(self, roadmap_data: Dict) -> List:
        """Build learning resources section."""
        elements = []
        
        elements.append(Paragraph("Recommended Learning Resources", self.styles['CustomSubtitle']))
        
        resources = roadmap_data.get('learning_resources', [])
        
        if resources:
            for resource in resources:
                resource_text = f"""
                <b>{resource.get('title', 'Resource')}</b><br/>
                Type: {resource.get('type', 'Online Course')}<br/>
                Platform: {resource.get('platform', 'N/A')}<br/>
                <i>{resource.get('description', '')}</i>
                """
                elements.append(Paragraph(resource_text, self.styles['BodyText']))
                elements.append(Spacer(1, 0.15 * inch))
        else:
            elements.append(Paragraph(
                "Customized resources will be recommended based on your learning preferences.",
                self.styles['BodyText']
            ))
        
        elements.append(Spacer(1, 0.2 * inch))
        
        return elements
    
    def _build_projects(self, roadmap_data: Dict) -> List:
        """Build projects section."""
        elements = []
        
        elements.append(Paragraph("Recommended Projects", self.styles['CustomSubtitle']))
        
        projects = roadmap_data.get('projects', [])
        
        if projects:
            for i, project in enumerate(projects, 1):
                project_text = f"""
                <b>Project {i}: {project.get('title', 'Portfolio Project')}</b><br/>
                Difficulty: {project.get('difficulty', 'Intermediate')}<br/>
                Duration: {project.get('duration', '2-4 weeks')}<br/>
                <i>{project.get('description', '')}</i><br/>
                Skills practiced: {', '.join(project.get('skills', []))}
                """
                elements.append(Paragraph(project_text, self.styles['BodyText']))
                elements.append(Spacer(1, 0.2 * inch))
        else:
            elements.append(Paragraph(
                "Custom project ideas will be suggested to build your portfolio.",
                self.styles['BodyText']
            ))
        
        return elements
    
    def _build_footer(self) -> List:
        """Build PDF footer."""
        elements = []
        
        elements.append(Spacer(1, 0.5 * inch))
        
        footer_text = """
        <i>This roadmap was generated by Acharya, your AI career mentor. 
        Remember, this is a guide - adjust the pace based on your circumstances. 
        Stay consistent, keep learning, and don't hesitate to seek help when needed.</i>
        """
        
        elements.append(Paragraph(footer_text, self.styles['BodyText']))
        
        return elements


# Global generator instance
_generator: RoadmapGenerator = None


def get_roadmap_generator() -> RoadmapGenerator:
    """Get global roadmap generator instance."""
    global _generator
    if _generator is None:
        _generator = RoadmapGenerator()
    return _generator
