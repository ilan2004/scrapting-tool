"""
Data collection orchestrator for coordinating parallel scraping from multiple sources.

This module implements the DataCollectionOrchestrator class that coordinates
parallel data collection from all available scrapers, handles source failures
gracefully, and tracks attempted and failed sources.
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import List, Optional, Dict, Type
import logging

from src.models import Business, AgeSignal, DataSource
from src.config import Config, config as default_config
from src.logging_config import LoggerMixin
from src.base_scraper import BaseScraper
from src.review_scraper import ReviewScraper
from src.photo_scraper import PhotoScraper
from src.whois_lookup import WHOISLookup
from src.citation_scraper import CitationScraper
from src.wayback_scraper import WaybackScraper
from src.govdb_query import GovDBQuery


class DataCollectionResult:
    """
    Result of data collection for a business.
    
    Contains all collected age signals along with metadata about
    which sources were attempted and which failed.
    """
    
    def __init__(self, business: Business):
        """
        Initialize data collection result.
        
        Args:
            business: Business record being processed.
        """
        self.business = business
        self.signals: List[AgeSignal] = []
        self.attempted_sources: List[DataSource] = []
        self.failed_sources: List[DataSource] = []
        self.errors: Dict[DataSource, str] = {}
    
    def add_signal(self, signal: AgeSignal) -> None:
        """
        Add a successfully collected age signal.
        
        Args:
            signal: Age signal to add.
        """
        self.signals.append(signal)
    
    def mark_attempted(self, source: DataSource) -> None:
        """
        Mark a data source as attempted.
        
        Args:
            source: Data source that was attempted.
        """
        if source not in self.attempted_sources:
            self.attempted_sources.append(source)
    
    def mark_failed(self, source: DataSource, error: str = "") -> None:
        """
        Mark a data source as failed.
        
        Args:
            source: Data source that failed.
            error: Error message describing the failure.
        """
        if source not in self.failed_sources:
            self.failed_sources.append(source)
        if error:
            self.errors[source] = error


class DataCollectionOrchestrator(LoggerMixin):
    """
    Orchestrator for coordinating parallel data collection from multiple sources.
    
    This class manages the execution of multiple scrapers in parallel,
    handles failures gracefully, and ensures that processing continues
    even when individual sources fail.
    
    Implements Requirements:
    - 2.7: Continue processing when data sources fail
    - 10.2: Log errors and continue with remaining sources
    - 10.3: Skip sources that timeout after 30 seconds
    - 10.4: Process businesses with at least one successful signal
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize data collection orchestrator.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        self.config = config or default_config
        self.scrapers: List[BaseScraper] = []
        self._initialize_scrapers()
    
    def _initialize_scrapers(self) -> None:
        """
        Initialize all available scrapers.
        
        Creates instances of all scraper classes and stores them
        for use during data collection.
        """
        scraper_classes: List[Type[BaseScraper]] = [
            ReviewScraper,
            PhotoScraper,
            WHOISLookup,
            CitationScraper,
            WaybackScraper,
            GovDBQuery,
        ]
        
        for scraper_class in scraper_classes:
            try:
                scraper = scraper_class(self.config)
                self.scrapers.append(scraper)
                self.logger.debug(
                    f"Initialized scraper: {scraper.get_source_name().value}"
                )
            except Exception as e:
                self.logger.error(
                    f"Failed to initialize scraper {scraper_class.__name__}: {str(e)}"
                )
    
    def collect_age_signals(self, business: Business) -> DataCollectionResult:
        """
        Collect age signals from all available sources.
        
        This method coordinates parallel scraping from all sources,
        handles failures gracefully, and returns all collected signals
        along with metadata about attempted and failed sources.
        
        Implements:
        - Requirement 2.7: Continue processing when sources fail
        - Requirement 10.2: Log errors and continue with remaining sources
        - Requirement 10.3: Skip sources that timeout
        
        Args:
            business: Business record to collect data for.
        
        Returns:
            DataCollectionResult containing signals and metadata.
        """
        self.logger.info(
            f"Starting data collection for business: {business.name} (ID: {business.id})"
        )
        
        result = DataCollectionResult(business)
        
        # Use ThreadPoolExecutor for parallel scraping
        max_workers = self.config.batchProcessing.maxConcurrency
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all scraping tasks
            future_to_scraper = {
                executor.submit(self._scrape_with_error_handling, scraper, business): scraper
                for scraper in self.scrapers
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_scraper):
                scraper = future_to_scraper[future]
                source = scraper.get_source_name()
                
                # Mark source as attempted
                result.mark_attempted(source)
                
                try:
                    signal = future.result()
                    
                    if signal:
                        result.add_signal(signal)
                        self.logger.info(
                            f"Successfully collected signal from {source.value} "
                            f"for {business.name}"
                        )
                    else:
                        result.mark_failed(source, "No signal returned")
                        self.logger.debug(
                            f"No signal collected from {source.value} "
                            f"for {business.name}"
                        )
                
                except Exception as e:
                    error_msg = f"{type(e).__name__}: {str(e)}"
                    result.mark_failed(source, error_msg)
                    self.logger.error(
                        f"Error collecting from {source.value} "
                        f"for {business.name}: {error_msg}"
                    )
        
        # Log summary
        self.logger.info(
            f"Data collection complete for {business.name}: "
            f"{len(result.signals)} signals collected, "
            f"{len(result.attempted_sources)} sources attempted, "
            f"{len(result.failed_sources)} sources failed"
        )
        
        return result
    
    def _scrape_with_error_handling(
        self,
        scraper: BaseScraper,
        business: Business
    ) -> Optional[AgeSignal]:
        """
        Execute scraper with comprehensive error handling.
        
        This method wraps the scraper's scrape() method with error
        handling to ensure that exceptions don't propagate and
        crash the orchestrator.
        
        Args:
            scraper: Scraper instance to execute.
            business: Business record to scrape.
        
        Returns:
            AgeSignal if successful, None otherwise.
        """
        try:
            return scraper.scrape(business)
        except Exception as e:
            self.logger.error(
                f"Unexpected error in {scraper.get_source_name().value} "
                f"scraper for {business.name}: {type(e).__name__}: {str(e)}"
            )
            return None
    
    def collect_from_source(
        self,
        business: Business,
        source: DataSource
    ) -> Optional[AgeSignal]:
        """
        Collect age signal from a specific data source.
        
        This method allows targeted collection from a single source,
        useful for testing or re-scraping specific sources.
        
        Args:
            business: Business record to collect data for.
            source: Specific data source to query.
        
        Returns:
            AgeSignal if successful, None otherwise.
        """
        # Find scraper for the specified source
        scraper = self._get_scraper_for_source(source)
        
        if not scraper:
            self.logger.error(
                f"No scraper available for source: {source.value}"
            )
            return None
        
        self.logger.info(
            f"Collecting from {source.value} for business: {business.name}"
        )
        
        try:
            signal = scraper.scrape(business)
            
            if signal:
                self.logger.info(
                    f"Successfully collected signal from {source.value}"
                )
            else:
                self.logger.debug(
                    f"No signal collected from {source.value}"
                )
            
            return signal
            
        except Exception as e:
            self.logger.error(
                f"Error collecting from {source.value}: "
                f"{type(e).__name__}: {str(e)}"
            )
            return None
    
    def _get_scraper_for_source(self, source: DataSource) -> Optional[BaseScraper]:
        """
        Get scraper instance for a specific data source.
        
        Args:
            source: Data source to find scraper for.
        
        Returns:
            Scraper instance if found, None otherwise.
        """
        for scraper in self.scrapers:
            if scraper.get_source_name() == source:
                return scraper
        return None
    
    def get_available_sources(self) -> List[DataSource]:
        """
        Get list of all available data sources.
        
        Returns:
            List of DataSource enums for all initialized scrapers.
        """
        return [scraper.get_source_name() for scraper in self.scrapers]
    
    def get_scraper_count(self) -> int:
        """
        Get number of initialized scrapers.
        
        Returns:
            Number of scrapers available.
        """
        return len(self.scrapers)
