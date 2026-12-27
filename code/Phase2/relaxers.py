
from abc import ABC, abstractmethod
from node import Node

class Relaxer(ABC):
    """ Abstract base class for algorithms that relax a pile."""

    @property 
    @abstractmethod
    def name(self) -> str:
        """ name of the relaxer for tables and plots"""
        ...

    @abstractmethod
    def relax(self, nodes: list[Node]):
        """ Relax algorithms that topple unstable nodes until a pile is stable """
        ...


class ScanRelaxer(Relaxer):
    """ Algorithm for relaxing a pile by scanning the nodes in order. """

    @property
    def name(self) -> str:
        """Return the name of the relaxer."""
        return "scan"

    def relax(self, nodes: list[Node]) -> tuple[int, int]:
        """ Repeatedly find and topple unstable cells until the pile is stable.
        After a toppling, the scan continues from the smallest number among the toppled node and its neighbours.
        Returns (number of topplings, number of lost grains) """

        number_of_topplings, number_of_lost_grains = 0, 0

        i = 0
        while i < len(nodes):
            node = nodes[i]

            # if the node is unstable topple
            if node.is_unstable:
                number_of_lost_grains += node.topple()
                number_of_topplings += 1

                # add a grain to each neighbour
                for nb in node.neighbours:
                    nodes[nb].add_grain()

                # continue from smallest neighbour, if it is less than than the current node
                smallest_neighbour = min(node.neighbours, default=i)
                if smallest_neighbour < i:
                    i = smallest_neighbour
            else:
                i += 1

        return number_of_topplings, number_of_lost_grains 
      

class StackRelaxer(Relaxer):
    """ Algorithm for relaxing a pile by keeping a stack of the nodes that may be unstable. """

    @property
    def name(self) -> str:
        """ Returns the name of the relaxer """
        return "stack"

    def relax(self, nodes: list[Node]) -> tuple[int, int]:
        """ Topple unstable nodes by keeping a stack of nodes that may be unstable.
        A node is assumed to be unstable when its height is at least its threshold.
        Only nodes that have just received a grain are checked again. 
        Returns (number of topplings, number of lost grains) """


        number_of_topplings, number_of_lost_grains = 0, 0
        stack = [] # numbers of the nodes that may be unstable

        # loop through the list of nodes once
        for node in range(len(nodes)):
            if nodes[node].is_unstable:
                stack.append(node)

        while len(stack) > 0:
            v = stack.pop() # removes and returns last element of list
            node = nodes[v] # store the node as current  

            while node.is_unstable:
                number_of_lost_grains += node.topple()
                number_of_topplings += 1

                for nb in node.neighbours:
                    nodes[nb].add_grain()
                    if nodes[nb].is_unstable:
                        stack.append(nb)

        
        return number_of_topplings, number_of_lost_grains
                


                

            
        






