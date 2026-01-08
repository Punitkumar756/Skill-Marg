"""
Job Market Integration Service
Fetches real-time job market data from various APIs
"""

import httpx
from typing import Dict, List, Optional
from loguru import logger
from datetime import datetime

from config import get_settings

settings = get_settings()


class JobMarketService:
    """Service for fetching job market data from multiple sources."""
    
    def __init__(self):
        """Initialize job market service."""
        self.adzuna_base_url = "https://api.adzuna.com/v1/api"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_job_trends(
        self,
        job_title: str,
        location: str = "India",
        country_code: str = "in"
    ) -> Dict:
        """
        Get job market trends for a specific role.
        
        Args:
            job_title: Job title to search
            location: Location (default: India)
            country_code: Country code (default: in)
            
        Returns:
            Dict with job trends data
        """
        try:
            # Get data from multiple sources
            adzuna_data = await self._fetch_adzuna_data(job_title, location, country_code)
            
            # Aggregate and analyze
            trends = {
                "job_title": job_title,
                "location": location,
                "job_count": adzuna_data.get("job_count", 0),
                "avg_salary": adzuna_data.get("avg_salary"),
                "salary_range": adzuna_data.get("salary_range"),
                "top_skills": adzuna_data.get("top_skills", []),
                "demand_trend": self._analyze_demand_trend(adzuna_data),
                "top_companies": adzuna_data.get("top_companies", []),
                "last_updated": datetime.now().isoformat()
            }
            
            logger.info(f"Fetched job trends for {job_title} in {location}")
            return trends
            
        except Exception as e:
            logger.error(f"Error fetching job trends: {e}")
            return self._get_fallback_data(job_title, location)
    
    async def _fetch_adzuna_data(
        self,
        job_title: str,
        location: str,
        country_code: str
    ) -> Dict:
        """
        Fetch data from Adzuna API.
        
        Args:
            job_title: Job title to search
            location: Location
            country_code: Country code
            
        Returns:
            Parsed Adzuna data
        """
        if not settings.adzuna_app_id or not settings.adzuna_app_key:
            logger.warning("Adzuna API credentials not configured")
            return {}
        
        try:
            # Search jobs
            search_url = f"{self.adzuna_base_url}/jobs/{country_code}/search/1"
            params = {
                "app_id": settings.adzuna_app_id,
                "app_key": settings.adzuna_app_key,
                "what": job_title,
                "where": location,
                "results_per_page": 50
            }
            
            response = await self.client.get(search_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Get salary histogram
            histogram_url = f"{self.adzuna_base_url}/jobs/{country_code}/histogram"
            histogram_params = {
                "app_id": settings.adzuna_app_id,
                "app_key": settings.adzuna_app_key,
                "what": job_title,
                "where": location
            }
            
            histogram_response = await self.client.get(histogram_url, params=histogram_params)
            histogram_data = histogram_response.json() if histogram_response.status_code == 200 else {}
            
            # Parse results
            jobs = data.get("results", [])
            
            return {
                "job_count": data.get("count", 0),
                "avg_salary": self._calculate_avg_salary(jobs),
                "salary_range": self._get_salary_range(histogram_data),
                "top_skills": self._extract_top_skills(jobs),
                "top_companies": self._extract_top_companies(jobs),
                "raw_data": data
            }
            
        except Exception as e:
            logger.error(f"Adzuna API error: {e}")
            return {}
    
    def _calculate_avg_salary(self, jobs: List[Dict]) -> Optional[float]:
        """Calculate average salary from job listings."""
        salaries = []
        
        for job in jobs:
            salary_min = job.get("salary_min")
            salary_max = job.get("salary_max")
            
            if salary_min and salary_max:
                avg = (salary_min + salary_max) / 2
                salaries.append(avg)
        
        if salaries:
            return sum(salaries) / len(salaries)
        return None
    
    def _get_salary_range(self, histogram_data: Dict) -> Optional[Dict]:
        """Extract salary range from histogram data."""
        histogram = histogram_data.get("histogram", {})
        
        if histogram:
            salary_bins = list(histogram.keys())
            if salary_bins:
                return {
                    "min": min([int(k) for k in salary_bins if k.isdigit()], default=None),
                    "max": max([int(k) for k in salary_bins if k.isdigit()], default=None)
                }
        return None
    
    def _extract_top_skills(self, jobs: List[Dict], top_n: int = 10) -> List[str]:
        """Extract most mentioned skills from job descriptions."""
        # Common tech skills to look for
        skill_keywords = [
            "python", "java", "javascript", "react", "angular", "vue",
            "sql", "aws", "azure", "docker", "kubernetes", "git",
            "machine learning", "data science", "agile", "scrum"
        ]
        
        skill_counts = {skill: 0 for skill in skill_keywords}
        
        for job in jobs:
            description = (job.get("description", "") + " " + 
                         job.get("title", "")).lower()
            
            for skill in skill_keywords:
                if skill in description:
                    skill_counts[skill] += 1
        
        # Sort by count and return top N
        sorted_skills = sorted(
            skill_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [skill for skill, count in sorted_skills[:top_n] if count > 0]
    
    def _extract_top_companies(self, jobs: List[Dict], top_n: int = 10) -> List[str]:
        """Extract top hiring companies."""
        company_counts = {}
        
        for job in jobs:
            company = job.get("company", {}).get("display_name")
            if company:
                company_counts[company] = company_counts.get(company, 0) + 1
        
        sorted_companies = sorted(
            company_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [company for company, count in sorted_companies[:top_n]]
    
    def _analyze_demand_trend(self, data: Dict) -> str:
        """
        Analyze demand trend based on job count.
        
        Returns:
            "rising", "stable", or "declining"
        """
        job_count = data.get("job_count", 0)
        
        # Simple heuristic (in production, compare with historical data)
        if job_count > 1000:
            return "rising"
        elif job_count > 100:
            return "stable"
        else:
            return "declining"
    
    def _get_fallback_data(self, job_title: str, location: str) -> Dict:
        """
        Provide fallback data when APIs are unavailable.
        
        Args:
            job_title: Job title
            location: Location
            
        Returns:
            Basic fallback data structure
        """
        return {
            "job_title": job_title,
            "location": location,
            "job_count": None,
            "avg_salary": None,
            "salary_range": None,
            "top_skills": [],
            "demand_trend": "unknown",
            "top_companies": [],
            "last_updated": datetime.now().isoformat(),
            "note": "Real-time data unavailable. Please configure API keys."
        }
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()


# Global service instance
_job_market_service: Optional[JobMarketService] = None


def get_job_market_service() -> JobMarketService:
    """Get global job market service instance."""
    global _job_market_service
    if _job_market_service is None:
        _job_market_service = JobMarketService()
    return _job_market_service
