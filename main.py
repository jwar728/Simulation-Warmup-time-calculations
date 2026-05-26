# This is a sample Python script.
import numpy as np
import matplotlib.pyplot as plt
from Simulation import Simulation
"""
Simulates a probalistic customer and demand, over a set time span including a given warm up period.

Parameters:
    time_length (int): The length of time to simulate (excluding warm up time).
    time_step_size (int | float): The amount of time that passes between each evaluation.
    warm_up_time (int | float): Time the warm up period (Time before captured values) lasts.
    starting_stock (int): The initial stock in the warm up period.
    lead_time (int | float): time it takes stock to arrive after order is placed
    mu_customers (int | float): The average customers serviced in a time step.
    sigma_customers (int | float): The standard deviation of a customers serviced in a time step.
    mu_purchase (int | float): The average amount purchase by a customer.
    sigma_purchase (int | float): The standard deviation of a customers purchase amount.
    order_limit (int): The amount the stock must reach before a re order is placed.
    order_amount (int): The amount of stock that is ordered when the limit is reached.
    

"""
"""
class Simulation:
    def __init__(self, time_length: int, time_step_size: int|float, warm_up_time: int|float, starting_stock: int|float, lead_time: int|float , mu_customers: int|float, sigma_customers: int|float, mu_purchase: int|float, sigma_purchase: int|float, order_limit: int, order_amount: int):
        self.time_length = time_length
        self.time_step_size = time_step_size
        self.warm_up_time = warm_up_time
        self.starting_stock = starting_stock
        self.lead_time = lead_time
        self.mu_customers = mu_customers
        self.sigma_customers = sigma_customers
        self.mu_purchase = mu_purchase
        self.sigma_purchase = sigma_purchase
        self.order_limit = order_limit
        self.order_amount = order_amount

        self.failed_customers = 0
        self.failed_customers_times = []

        self.failed_customers_warmup = 0
        self.failed_customers_times_warmup = []

        self.stock_at_day = []

        self.days_run = []

        self.order_placed = False
        self.order_placed_times = []

        self.warm_up_times = [] # times at which warmup simulation was stepped
        self.warm_up_stock = [] # stock at each of the warmup simulation steps

        self.run()



    def run(self):
        order = -1
        stock = self.starting_stock
        for time_step in range(-self.warm_up_time, self.time_length, self.time_step_size):
            # add stock at start of day to stocks list
            self.stock_at_day.append(stock)
            self.days_run.append(time_step)

            if  self.order_placed and self.time_step_size*self.lead_time >= abs(time_step - self.order_placed_times[-1]):
                stock += self.order_amount
                self.order_placed = False

            if stock <= self.order_limit and not self.order_placed:
                self.order_placed = True
                self.order_placed_times.append(time_step)


    def warm_up(self):
        # initialise stock
        stock = self.starting_stock
        for time_step in range(0, self.warm_up_time, self.time_step_size):
            self.warm_up_stock.append(stock)
            self.warm_up_times.append(time_step)

            stock = self.step_normal_dist_demand(stock, time_step, True)

            stock = self.order(stock, time_step)


    def step_normal_dist_demand(self, stock, time_step, warmup):

        # get number of customers for a given day (rounded up or down depending on)
        demand = int(np.round(np.random.normal(self.mu_customers, self.sigma_customers), 0))

        # for each customer remove their purchase (if possible), and also see if they were able to be served
        purchases = np.round(np.random.normal(self.mu_purchase, self.sigma_purchase, demand), 0)
        # for each customer purchase, check if it can be serviced, serve it or note it wasn't
        for purchase in purchases:
            if purchase <= stock:
                stock -= purchase
            elif warmup:
                self.failed_customers_warmup += 1
                self.failed_customers_times_warmup.append(time_step)
            else:
                self.failed_customers += 1
                self.failed_customers_times.append(time_step)

        return stock

    def order(self, stock, time_step):
        if stock <= self.order_limit:


    def bar_graph(self, title, time):
        stocks = self.stock_at_day

        # get times
        times = self.days_run

        colors = ["red" if t < 0 else "blue" for t in times]

        fig, ax = plt.subplots()

        ax.bar(times, stocks, color=colors)

        ax.axvline(0, color='black', linewidth=1, linestyle='--')


        ax.set_ylabel("Stock at given time")
        ax.set_title(time)
        ax.set_title(title)

        plt.show()

    def line_graph(self, time, title):
        stocks = self.stock_at_day
        times = self.days_run

        fig, ax = plt.subplots()
        ax.plot(times, stocks)
        ax.axvline(0, color='black', linewidth=1, linestyle='--')
        ax.set_ylabel("Stock at given " + time)

        ax.plot(self.failed_customers_times, np.zeros(len(self.failed_customers_times)), color="red", marker='o', linestyle='None')
        ax.set_title(time)
        ax.set_title(title)

        plt.show()

    def stats(self):
        run_out_rate = (len(self.failed_customers_times) / len(self.days_run))
        #failed_customers_rate = (len(self.failed_customers) / len(self.days_run))

        print(f"Failed: {self.failed_customers} customers")
        print(f"Ran out of stock: {run_out_rate*100:.2f}% of days")

"""

time_length = 5000
time_step_size = 1
warm_up_time = 50

starting_stock = 200

lead_time = 5

mu_customers = 1
sigma_customers = 0

mu_purchase = 30
sigma_purchase = 5

order_limit = 169
order_amount = 201

def graph_wait_time():
    sims = 1000
    warm_up_times = range(0, 1000, 50)
    averages = []
    for warm_up_time_var in warm_up_times:
        sims_av = []
        for _ in range(0, sims, 1):
            sim_var = Simulation(time_length, time_step_size, warm_up_time_var, starting_stock, lead_time, mu_customers,
                             sigma_customers, mu_purchase, sigma_purchase, order_amount, order_limit=order_limit)
            sims_av.append(average_difference(sim_var.stock_values[0], sim_var.stock_values[1]))
        averages.append(np.average(np.array(sims_av)))

    fig, ax = plt.subplots()
    ax.plot(warm_up_times, averages)
    ax.set_title(f"Average Difference between average warm up time and average simulation stock for {sims} simulations")
    ax.set_ylabel("Average Difference between average warm up time and average simulation stock")
    ax.set_xlabel("Length Warm up time")

    plt.show()

def average_difference(warmup_stock, sim_stock):
    warm_up_av = np.average(np.array(warmup_stock))
    sim_av = np.average(np.array(sim_stock))

    return np.abs(warm_up_av-sim_av)

def run_normal():
    np.set_printoptions(legacy='1.25')

    sim = Simulation(time_length, time_step_size, warm_up_time, starting_stock, lead_time, mu_customers,
                     sigma_customers, mu_purchase, sigma_purchase, order_amount, order_limit=order_limit)

    sim.bar_graph("stock example", "days")

    sim.__repr__()

    sim.stats()
    sim.warm_up_stats()

    print(f"For Sim:\nTimes: {sim.time_values[1]}\nStock: {(sim.stock_values[1])}\nOrder: {sim.order_requests[1]}")
    print(f"For Warmup:\nTimes: {sim.time_values[0]}\nStock: {(sim.stock_values[0])}\nOrder: {sim.order_requests[0]}")


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    graph_wait_time()