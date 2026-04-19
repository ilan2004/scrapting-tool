"""
Batch processor for processing multiple businesses in parallel.

This module implements the BatchProcessor class that handles batch processing
of businesses with progress tracking and error handling.
"""

import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import List, Callable, Optional

from src.models import Business, ProcessingJob, JobStatus, ScoredBusiness
from src.config import Config, config as default_config
from src.logging_config import LoggerMixin


class BatchProcessor(LoggerMixin):
    """
    Processor for batch processing of businesses.
    
    This class handles:
    - Accepting arrays of business records
    - Creating processing jobs with tracking
    - Processing businesses in parallel
    - Tracking progress and errors
    
    Implements Requirements:
    - 13.1: Accept batch input
    - 13.2: Parallel processing with configurable concurrency
    - 13.3: Progress tracking
    - 13.4: Continue on failures and report at end
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize batch processor.
        
        Args:
            config: Configuration object. If None, uses default configuration.
        """
        self.config = config or default_config
    
    def create_job(self, businesses: List[Business]) -> ProcessingJob:
        """
        Create a processing job for a batch of businesses.
        
        Implements Requirement 13.1
        
        Args:
            businesses: List of businesses to process.
        
        Returns:
            ProcessingJob with job ID and total count.
        """
        job_id = str(uuid.uuid4())
        
        job = ProcessingJob(
            jobId=job_id,
            totalBusinesses=len(businesses),
            status=JobStatus.PENDING
        )
        
        self.logger.info(
            f"Created processing job {job_id} for {len(businesses)} businesses"
        )
        
        return job
    
    def process_batch(
        self,
        businesses: List[Business],
        process_func: Callable[[Business], ScoredBusiness],
        progress_callback: Optional[Callable[[ProcessingJob], None]] = None
    ) -> ProcessingJob:
        """
        Process a batch of businesses in parallel.
        
        Implements:
        - Requirement 13.2: Parallel processing
        - Requirement 13.3: Progress tracking
        - Requirement 13.4: Error isolation
        
        Args:
            businesses: List of businesses to process.
            process_func: Function to process each business.
            progress_callback: Optional callback for progress updates.
        
        Returns:
            Completed ProcessingJob with results and errors.
        """
        # Create job
        job = self.create_job(businesses)
        job.status = JobStatus.RUNNING
        
        self.logger.info(f"Starting batch processing for job {job.jobId}")
        
        # Get concurrency limit from config
        max_workers = self.config.batchProcessing.maxConcurrency
        progress_interval = self.config.batchProcessing.progressUpdateInterval
        
        # Process in parallel
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_business = {
                executor.submit(self._process_with_error_handling, business, process_func): business
                for business in businesses
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_business):
                business = future_to_business[future]
                
                try:
                    result = future.result()
                    
                    if result:
                        results.append(result)
                        job.successCount += 1
                    else:
                        job.failedCount += 1
                        job.errors.append({
                            'business_id': business.id,
                            'business_name': business.name,
                            'error': 'Processing returned None',
                            'timestamp': datetime.now().isoformat()
                        })
                
                except Exception as e:
                    job.failedCount += 1
                    job.errors.append({
                        'business_id': business.id,
                        'business_name': business.name,
                        'error': f"{type(e).__name__}: {str(e)}",
                        'timestamp': datetime.now().isoformat()
                    })
                    
                    self.logger.error(
                        f"Error processing {business.name}: {str(e)}"
                    )
                
                # Update progress
                job.processedCount += 1
                
                # Call progress callback
                if progress_callback and job.processedCount % progress_interval == 0:
                    progress_callback(job)
                    self.logger.info(
                        f"Progress: {job.processedCount}/{job.totalBusinesses} "
                        f"({job.get_progress_percentage():.1f}%)"
                    )
        
        # Mark job as completed
        job.status = JobStatus.COMPLETED
        job.completedAt = datetime.now()
        
        self.logger.info(
            f"Batch processing completed for job {job.jobId}: "
            f"{job.successCount} successful, {job.failedCount} failed"
        )
        
        return job
    
    def _process_with_error_handling(
        self,
        business: Business,
        process_func: Callable[[Business], ScoredBusiness]
    ) -> Optional[ScoredBusiness]:
        """
        Process a single business with error handling.
        
        Args:
            business: Business to process.
            process_func: Processing function.
        
        Returns:
            ScoredBusiness if successful, None otherwise.
        """
        try:
            return process_func(business)
        except Exception as e:
            self.logger.error(
                f"Error processing business {business.name}: "
                f"{type(e).__name__}: {str(e)}"
            )
            return None
