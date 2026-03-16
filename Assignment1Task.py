import threading
import time
import random

from printDoc import printDoc
from printList import printList

class Assignment1:
    # Simulation Initialisation parameters
    NUM_MACHINES = 50        # Number of machines that issue print requests
    NUM_PRINTERS = 5         # Number of printers in the system
    SIMULATION_TIME = 30     # Total simulation time in seconds
    MAX_PRINTER_SLEEP = 3    # Maximum sleep time for printers
    MAX_MACHINE_SLEEP = 5    # Maximum sleep time for machines

    # Initialise simulation variables
    def __init__(self):
        self.sim_active = True
        self.print_list = printList()  # Create an empty list of print requests
        self.mThreads = []             # list for machine threads
        self.pThreads = []             # list for printer threads

        self.queue_sem = threading.Semaphore(self.NUM_PRINTERS)  # 计数信号量：控制队列容量(5)
        self.mutex = threading.Semaphore(1)

    def startSimulation(self):
        # Create Machine and Printer threads
        for machine_id in range(1, self.NUM_MACHINES + 1):
            m_thread = self.machineThread(machine_id, self)
            self.mThreads.append(m_thread)
        for printer_id in range(1, self.NUM_PRINTERS + 1):
            p_thread = self.printerThread(printer_id, self)
            self.pThreads.append(p_thread)
            
        # Start all the threads
        for t in self.mThreads:
            t.start()
        for t in self.pThreads:
            t.start()

        # Let the simulation run for some time
        print(f"Simulation started for {self.SIMULATION_TIME} seconds...")
        time.sleep(self.SIMULATION_TIME)

        # Finish simulation
        self.sim_active = False
        print("\nSimulation time ended, waiting for printers to finish...")


        # Wait until all printer threads finish by joining them
        for t in self.pThreads:
            t.join()
        print("All printers finished. Simulation complete!")

    # Printer class
    class printerThread(threading.Thread):
        def __init__(self, printerID, outer):
            threading.Thread.__init__(self)
            self.printerID = printerID
            self.outer = outer  # Reference to the Assignment1 instance

        def run(self):
            while self.outer.sim_active:
                # Simulate printer taking some time to print the document
                self.printerSleep()
                # Grab the request at the head of the queue and print it
                self.printDox(self.printerID)

        def printerSleep(self):
            sleepSeconds = random.randint(1, self.outer.MAX_PRINTER_SLEEP)
            time.sleep(sleepSeconds)

        def printDox(self, printerID):
            self.outer.mutex.acquire()
            try:
                self.outer.print_list.queuePrint(printerID)
            finally:
                self.outer.mutex.release()
                self.outer.queue_sem.release()

    # Machine class
    class machineThread(threading.Thread):
        def __init__(self, machineID, outer):
            threading.Thread.__init__(self)
            self.machineID = machineID
            self.outer = outer  # Reference to the Assignment1 instance

        def run(self):
            while self.outer.sim_active:
                # Machine sleeps for a random amount of time
                self.machineSleep()
                # Machine wakes up and sends a print request
                try:
                    self.printRequest(self.machineID)
                finally:
                    self.postRequest(self.machineID)
        def machineSleep(self):
            sleepSeconds = random.randint(1, self.outer.MAX_MACHINE_SLEEP)
            time.sleep(sleepSeconds)


        def isRequestSafe(self, id):
            print(f"Machine {id} Checking queue availability")
            self.outer.queue_sem.acquire()
            self.outer.mutex.acquire()
            print(f"Machine {id} Queue available, will proceed to send request")

        def printRequest(self, id):
            print(f"Machine {id} Sent a print request")
            doc = printDoc(f"My name is machine {id}", id)
            self.outer.print_list.queueInsert(doc)

        def postRequest(self, id):
            self.outer.mutex.release()
            print(f"Machine {id} Released queue mutex semaphore")