import numpy as np
import scipy.stats as st
import matplotlib.pyplot as plt

class Simulation:
    def __init__(self, time_length: int, time_step_size: int | float, warm_up_time: int | float,
                 starting_stock: int | float, lead_time: int | float, mu_customers: int | float,
                 sigma_customers: int | float, mu_purchase: int | float, sigma_purchase: int | float, order_amount: int,
                 order_limit: int = None, out_of_stock_decimal: float = 0.95):
        self.time_length = time_length
        self.time_step_size = time_step_size
        self.warm_up_time = warm_up_time
        self.starting_stock = starting_stock
        self.lead_time = lead_time
        self.mu_customers = mu_customers
        self.sigma_customers = sigma_customers
        self.mu_purchase = mu_purchase
        self.sigma_purchase = sigma_purchase
        self.order_amount = order_amount

        if order_limit is not None:
            self.order_limit = order_limit
        else:
            z = st.norm.ppf(out_of_stock_decimal)
            self.order_limit = sigma_purchase * z * np.sqrt(lead_time) + mu_purchase * lead_time

        self.time_values = [[], []] # Time values for warmup and normal run time
        self.stock_values = [[], []] # Stock values for warm up and normal run time
        self.order_requests = [[], []] # Times at which a re order was requested
        self.failed_customers = [[], []] # Times at which simulation failed to serve a customer

        # order placed tracker
        self.order_placed = False

        # run warm up and simulation
        self.warm_up()
        self.run_simulation()

    def __repr__(self):
        print(f"Simulation Data:\n"
              f"Warmup ran until: {self.warm_up_time} time units, with a step of: {self.time_step_size} units, for: {len(self.time_values[0])} steps\n"
              f"Simulation ran until: {self.time_length} time units, with a step of: {self.time_step_size} units, for: {len(self.time_values[1])} steps\n"
              f"Started at stock: {self.starting_stock} units\n"
              f"Customer Data: Mean: {self.mu_customers}, std: {self.sigma_customers}\n"
              f"Purchase Data: Mean: {self.mu_purchase}, std: {self.sigma_purchase}\n"
              f"Re Order Data: Reorder Amount: {self.order_limit}, Order Amount: {self.order_amount}\n"
              f"Lead time: {self.lead_time} units\n"
              )


    """
    Runs the simulation
    """
    def run_simulation(self):
        # start this simulation at where warmup left off
        stock = self.stock_values[0][-1]
        time = 0
        for step in range(0, self.time_length, self.time_step_size):
            self.stock_values[1].append(stock)
            self.time_values[1].append(time)

            stock = self.step(time, stock)

            stock = self.order(time, stock)

            time += self.time_step_size


    """
    Period of time before the simulation reaches stability that must be run before the main simulation can be run
        
    """
    def warm_up(self):
        # add starting values to warm up setup
        self.time_values[0].append(0)
        self.stock_values[0].append(self.starting_stock)

        # if no warm up do not run
        if self.warm_up_time <= 0:
            return

        # set up a new simulation that will run as the warmup, this automatically runs
        warmup = Simulation(self.warm_up_time, self.time_step_size, 0, self.starting_stock,
                            self.lead_time, self.mu_customers, self.sigma_customers, self.mu_purchase,
                            self.sigma_purchase, self.order_amount, order_limit=self.order_limit)

        # add newly calculated stock onto calculated warmup simulation, maintaining starting values
        self.time_values[0][1:] = warmup.time_values[1]
        self.stock_values[0][1:] = warmup.stock_values[1]
        self.order_requests[0] = warmup.order_requests[1]
        self.failed_customers[0] = warmup.failed_customers[1]

        if warmup.order_placed:
            self.order_requests[1].append(self.order_requests[0][-1] - self.warm_up_time)
            self.order_placed = warmup.order_placed

    """
    Steps the simulation 1 in time not including re ordering
    
    Parameters:
        time: time at which the step occurs
        stock: current stock at that step
    
    Returns:
        stock: new stock after time step
    """
    def step(self, time, stock):
        # get number of customers for a given day (rounded up or down depending on)
        demand = int(np.round(np.random.normal(self.mu_customers, self.sigma_customers), 0))

        # for each customer remove their purchase (if possible), and
        purchases = np.round(np.random.normal(self.mu_purchase, self.sigma_purchase, demand), 0)

        # for each customer purchase, check if it can be serviced, serve it or note it wasn't
        for purchase in purchases:
            if purchase <= stock:
                stock -= purchase
            else:
                self.failed_customers[1].append(time)

        return stock

    """
    Manages re orders for more stock
    
    Parameters:
        time: time at which the step occurs
        stock: current stock at that step
        
    Returns:
        stock: new stock after time step
    """
    def order(self, time, stock):
        # if the amount of stock is below the reorder amount
        if stock <= self.order_limit and self.order_placed == False:
            # and there are no orders then request and order, or if there is one, make sure it has been satisfied
            if len(self.order_requests[1]) == 0:
                self.order_requests[1].append(time)
                self.order_placed = True

            elif len(self.order_requests[1]) > 0 and self.order_requests[1][-1] <= time-(self.time_step_size * self.lead_time):
                self.order_requests[1].append(time)
                self.order_placed = True

        # if there is an order, and it needs to be satisfied, satisfy it.
        if (len(self.order_requests[1]) > 0 and self.order_requests[1][-1] == time - (
                self.time_step_size * self.lead_time)) and self.order_placed:
            stock += self.order_amount
            self.order_placed = False

        return stock

    def stats(self):
        highest = np.max(np.array(self.stock_values[1]))
        lowest = np.min(np.array(self.stock_values[1]))
        average = np.average(np.array(self.stock_values[1]))
        print(f"In Simulation:\nFailed to serve: {len(self.failed_customers[1])} Customers,\n"
              f"% of Days Failed to Serve: {100 * len(self.failed_customers[1])/len(self.time_values[1])} %,\n"
              f"Highest and Lowest Stocks: {highest} units & {lowest} units,\n"
              f"Average stock: {average} units")

    def warm_up_stats(self):
        highest = np.max(self.stock_values[0])
        lowest = np.min(self.stock_values[0])
        average = np.average(self.stock_values[0])
        print(f"In Warmup:\nFailed to serve: {len(self.failed_customers[0])} Customers,\n"
              f"% of Days Failed to Serve: {100 * len(self.failed_customers[0]) / len(self.time_values[0])} %,\n"
              f"Highest and Lowest Stocks: {highest} units & {lowest} units,\n"
              f"Average stock: {average} units")

    def bar_graph(self, title, time, warmup=True):
        if not warmup:
            stocks = self.stock_values[1]

            times =  self.time_values[1]

        else:
            stocks = self.stock_values[0] + self.stock_values[1]

            times = [x - self.warm_up_time for x in self.time_values[0]] + self.time_values[1]

        colors = ["red" if t < 0 else "blue" for t in times]

        fig, ax = plt.subplots()

        ax.bar(times, stocks, color=colors)

        ax.axvline(0, color='black', linewidth=1, linestyle='--')

        ax.set_ylabel("Stock at given time")
        ax.set_title(time)
        ax.set_title(title)

        plt.show()