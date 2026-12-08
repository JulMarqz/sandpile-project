
from abc import ABC, abstractmethod
from node import Node

class Relaxer(ABC):

    @property 
    @abstractmethod
    def name(self) -> str:
        """ name of the relaxer for tables and plots"""

    @abstractmethod
    def relax(self, nodes: list[Node]):
        """ Topples unstable nodes until all are stable. 
        Returns (number of topplings, number of lost grains) """
        ...


class ScanRelaxer(Relaxer):
    """ Repeatedly find and topple unstable cells until the pile is stable. 
    Returns (number of topplings, number of lost grains) """
    # From phase 1

    @property
    def name(self) -> str:
        ...

    def relax(self, nodes: list[Node]) -> tuple[int, int]:
        ...

class StackRelaxer(Relaxer):

    @property
    def name(self) -> str:
        ...

    def relax(self, nodes: list[Node]) -> tuple[int, int]:
        ...


