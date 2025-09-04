
import threading
import logging
from typing import Dict, List, Optional

class Machine:
    """测试机器实体，记录ID、IP、能力及锁定状态"""
    def __init__(self, machine_id: str, ip: str, capabilities: List[str]):
        self.machine_id = machine_id
        self.ip = ip
        self.capabilities = capabilities  # 如 ["ui_android", "api"]
        self.locked = False
        self.locked_by = None
        self.lock_time = None

class MachinePool:
    def __init__(self):
        """初始化机器池，管理测试机器的分配/释放"""
        self.machines = []
        self.lock = threading.Lock()  # 保证线程安全
        self.logger = logging.getLogger(__name__)

    def add_machine(self, machine: Machine):
        """向资源池添加机器"""
        with self.lock:
            self.machines.append(machine)
            self.logger.info(f"Added machine {machine.machine_id} ({machine.ip}) to pool.")

    def allocate_machine(self, required_capabilities: List[str]) -> Optional[Machine]:
        """分配满足能力要求的机器"""
        with self.lock:
            for machine in self.machines:
                if (not machine.locked) and all(cap in machine.capabilities for cap in required_capabilities):
                    machine.locked = True
                    machine.locked_by = threading.current_thread().name
                    machine.lock_time = time.time()
                    self.logger.info(f"Allocated machine {machine.machine_id} to {machine.locked_by}.")
                    return machine
            self.logger.warning(f"No machine available with capabilities: {required_capabilities}.")
            return None

    def release_machine(self, machine_id: str) -> bool:
        """释放机器回资源池"""
        with self.lock:
            for machine in self.machines:
                if machine.machine_id == machine_id and machine.locked:
                    machine.locked = False
                    machine.locked_by = None
                    self.logger.info(f"Released machine {machine_id}.")
                    return True
            self.logger.error(f"Machine {machine_id} not found or not locked.")
            return False
