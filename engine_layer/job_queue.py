
import queue
import threading
import time
import logging
from typing import Callable, Dict, Any

class Job:
    """测试任务实体，封装任务ID、执行函数、参数"""
    def __init__(self, job_id: str, task_func: Callable, params: Dict = None):
        self.job_id = job_id
        self.task_func = task_func
        self.params = params or {}
        self.create_time = time.time()
        self.status = "pending"  # pending/running/completed/failed
        self.result = None

class JobQueue:
    def __init__(self, max_workers: int = 3):
        """初始化任务队列，支持并发执行"""
        self.queue = queue.Queue()
        self.workers = []
        self.max_workers = max_workers
        self.running = False
        self.logger = logging.getLogger(__name__)

    def start(self):
        """启动任务队列的工作线程"""
        if self.running:
            return
        
        self.running = True
        for _ in range(self.max_workers):
            worker = threading.Thread(target=self._worker_loop)
            worker.daemon = True
            worker.start()
            self.workers.append(worker)
        self.logger.info(f"Job queue started with {self.max_workers} workers.")

    def stop(self):
        """停止任务队列"""
        self.running = False
        for worker in self.workers:
            worker.join(timeout=1)
        self.logger.info("Job queue stopped.")

    def add_job(self, job: Job) -> bool:
        """向队列添加任务"""
        if not self.running:
            self.logger.error("Job queue not running, cannot add job.")
            return False
        
        self.queue.put(job)
        self.logger.info(f"Added job {job.job_id} to queue.")
        return True

    def _worker_loop(self):
        """工作线程：消费队列中的任务并执行"""
        while self.running:
            try:
                job = self.queue.get(block=True, timeout=1)
                job.status = "running"
                self.logger.info(f"Executing job {job.job_id}.")
                
                try:
                    job.result = job.task_func(**job.params)
                    job.status = "completed"
                    self.logger.info(f"Job {job.job_id} completed successfully.")
                except Exception as e:
                    job.result = str(e)
                    job.status = "failed"
                    self.logger.error(f"Job {job.job_id} failed: {str(e)}.")
                
                self.queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Worker loop error: {str(e)}.")
