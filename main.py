# This is a sample Python script.
import numpy as np
import matplotlib.pyplot as plt

"""
Simulates a probalistic customer and demand, over a set time span including a given warm up period.

Parameters:
    time_length (int): The length of time to simulate (excluding warm up time).
    time_step_size (int | float): The amount of time that passes between each evaluation.
    warm_up_time (int | float): Time the warm up period (Time before captured values) lasts.
    starting_stock (int): The initial stock in the warm up period.
    mu_customers (int | float): The average customers serviced in a time step.
    sigma_customers (int | float): The standard deviation of a customers serviced in a time step.
    mu_purchase (int | float): The average amount purchase by a customer.
    sigma_purchase (int | float): The standard deviation of a customers purchase amount.
    order_limit (int): The amount the stock must reach before a re order is placed.
    order_amount (int): The amount of stock that is ordered when the limit is reached.
    

"""
class Simulation:
    def __init__(self, time_length: int, time_step_size: int|float, warm_up_time: int|float, starting_stock: int|float, mu_customers: int|float, sigma_customers: int|float, mu_purchase: int|float, sigma_purchase: int|float, order_limit: int, order_amount: int):
        self.time_length = time_length
        self.time_step_size = time_step_size
        self.warm_up_time = warm_up_time
        self.starting_stock = starting_stock
        self.mu_customers = mu_customers
        self.sigma_customers = sigma_customers
        self.mu_purchase = mu_purchase
        self.sigma_purchase = sigma_purchase
        self.order_limit = order_limit
        self.order_amount = order_amount

        self.failed_customers = []
        self.failed_customers_times = []
        self.stock_at_day = []

        self.days_run = []

        self.run()

    def run(self):
        stock = self.starting_stock
        for time_step in range(-self.warm_up_time, self.time_length, self.time_step_size):
            # add stock at start of day to stocks list
            self.stock_at_day.append(stock)
            self.days_run.append(time_step)

            # get number of customers for a given day (rounded up or down depending on)
            demand = int(np.round(np.random.normal(self.mu_customers, self.sigma_customers), 0))

            # for each customer remove their purchase (if possible), and also see if they were able to be served
            purchases = np.round(np.random.normal(self.mu_purchase, self.sigma_purchase, demand), 0)
            # for each customer purchase, check if it can be serviced, serve it or note it wasn't
            for purchase in purchases:
                if purchase <= stock:
                    stock -= purchase
                else:
                    self.failed_customers.append(1)
                    self.failed_customers_times.append(time_step)

            # re-order stock if below given stick limit
            if stock <= self.order_limit:
                stock += self.order_amount

    def step_normal_dist_demand(self):
        pass

    def step_uniform_dist_demand(self):
        pass

    def step_fixed_demand(self):
        pass


    def graph(self, title, time, warmup: bool = False):
        stocks = self.stock_at_day if warmup else self.stock_at_day[self.warm_up_time:self.time_length]

        # get times
        times = self.days_run if warmup else range(0, self.time_length, self.time_step_size)

        title = title + " with warmup included" if warmup else title

        colors = ["red" if t < 0 else "steelblue" for t in times]

        fig, ax = plt.subplots()

        ax.bar(times, stocks, color=colors)

        ax.axvline(0, color='black', linewidth=0.1, linestyle='--')

        for bar, failed in zip(self.failed_customers_times, self.failed_customers):
            width = bar.get_width()

            # Position text slightly outside bar
            if width >= 0:
                x_text = width + 0.3
                ha = 'left'
            else:
                x_text = width - 0.3
                ha = 'right'

            ax.text(
                x_text,
                bar.get_y() + bar.get_height() / 2,
                f"Failed Customers: {failed}",
                va='center',
                ha=ha,
                fontsize=9
            )

        ax.set_ylabel("Stock at given time")
        ax.set_title(time)
        ax.set_title(title)

        plt.show()

# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    time_length = 1000
    time_step_size = 1
    warm_up_time = 100

    starting_stock = 500

    mu_customers = 20
    sigma_customers = 5

    mu_purchase = 3
    sigma_purchase = 1

    order_limit = 100
    order_amount = 400
    sim = Simulation(time_length, time_step_size, warm_up_time, starting_stock, mu_customers, sigma_customers, mu_purchase, sigma_purchase, order_limit, order_amount)

    sim.graph("days", "stock example", True)

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
