import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import csv
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from collections import defaultdict
import os

class FinanceTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Finance Tracker")
        self.root.geometry("1200x800")
        
        # Data storage
        self.data_file = "finance_data.json"
        self.transactions = []
        self.load_data()
        
        # Categories
        self.expense_categories = ["Groceries", "Rent", "Utilities", "Transportation", 
                                 "Entertainment", "Healthcare", "Dining", "Shopping", "Other"]
        self.income_categories = ["Salary", "Freelance", "Investment", "Gift", "Other"]
        
        self.setup_ui()
        self.refresh_transaction_list()
        
    def setup_ui(self):
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Transaction tab
        self.transaction_frame = ttk.Frame(notebook)
        notebook.add(self.transaction_frame, text="Transactions")
        self.setup_transaction_tab()
        
        # Reports tab
        self.reports_frame = ttk.Frame(notebook)
        notebook.add(self.reports_frame, text="Reports")
        self.setup_reports_tab()
        
        # Analytics tab
        self.analytics_frame = ttk.Frame(notebook)
        notebook.add(self.analytics_frame, text="Analytics")
        self.setup_analytics_tab()
        
    def setup_transaction_tab(self):
        # Input frame
        input_frame = ttk.LabelFrame(self.transaction_frame, text="Add Transaction")
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Date
        ttk.Label(input_frame, text="Date:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(input_frame, textvariable=self.date_var, width=15).grid(row=0, column=1, padx=5, pady=5)
        
        # Type
        ttk.Label(input_frame, text="Type:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.type_var = tk.StringVar(value="expense")
        type_combo = ttk.Combobox(input_frame, textvariable=self.type_var, values=["income", "expense"], width=12)
        type_combo.grid(row=0, column=3, padx=5, pady=5)
        type_combo.bind("<<ComboboxSelected>>", self.update_categories)
        
        # Amount
        ttk.Label(input_frame, text="Amount:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.amount_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.amount_var, width=15).grid(row=1, column=1, padx=5, pady=5)
        
        # Category
        ttk.Label(input_frame, text="Category:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, width=15)
        self.category_combo.grid(row=1, column=3, padx=5, pady=5)
        self.update_categories()
        
        # Description
        ttk.Label(input_frame, text="Description:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.description_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.description_var, width=40).grid(row=2, column=1, columnspan=2, padx=5, pady=5, sticky=tk.W+tk.E)
        
        # Buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=3, column=0, columnspan=4, pady=10)
        
        ttk.Button(button_frame, text="Add Transaction", command=self.add_transaction).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Update", command=self.update_transaction).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=self.delete_transaction).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_inputs).pack(side=tk.LEFT, padx=5)
        
        # Transaction list
        list_frame = ttk.LabelFrame(self.transaction_frame, text="Transaction History")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview for transactions
        columns = ("Date", "Type", "Amount", "Category", "Description")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.bind("<Double-1>", self.load_transaction_for_edit)
        
        # Summary frame
        summary_frame = ttk.LabelFrame(self.transaction_frame, text="Summary")
        summary_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.summary_label = ttk.Label(summary_frame, text="", font=("Arial", 10, "bold"))
        self.summary_label.pack(pady=10)
        
    def setup_reports_tab(self):
        # Control frame
        control_frame = ttk.Frame(self.reports_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(control_frame, text="Report Period:").pack(side=tk.LEFT, padx=5)
        self.period_var = tk.StringVar(value="This Month")
        period_combo = ttk.Combobox(control_frame, textvariable=self.period_var, 
                                  values=["This Month", "Last Month", "Last 3 Months", "This Year", "All Time"])
        period_combo.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="Generate Report", command=self.generate_report).pack(side=tk.LEFT, padx=10)
        ttk.Button(control_frame, text="Export to CSV", command=self.export_to_csv).pack(side=tk.LEFT, padx=5)
        
        # Report text area
        self.report_text = tk.Text(self.reports_frame, height=30, font=("Consolas", 10))
        report_scrollbar = ttk.Scrollbar(self.reports_frame, orient=tk.VERTICAL, command=self.report_text.yview)
        self.report_text.configure(yscrollcommand=report_scrollbar.set)
        
        self.report_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=5)
        report_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=5)
        
    def setup_analytics_tab(self):
        # Control frame for analytics
        analytics_control = ttk.Frame(self.analytics_frame)
        analytics_control.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(analytics_control, text="Monthly Trends", command=self.show_monthly_trends).pack(side=tk.LEFT, padx=5)
        ttk.Button(analytics_control, text="Category Breakdown", command=self.show_category_breakdown).pack(side=tk.LEFT, padx=5)
        ttk.Button(analytics_control, text="Savings Trend", command=self.show_savings_trend).pack(side=tk.LEFT, padx=5)
        
        # Chart frame
        self.chart_frame = ttk.Frame(self.analytics_frame)
        self.chart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def update_categories(self, event=None):
        if self.type_var.get() == "income":
            self.category_combo['values'] = self.income_categories
        else:
            self.category_combo['values'] = self.expense_categories
        
    def add_transaction(self):
        try:
            # Validate inputs
            date = self.date_var.get()
            transaction_type = self.type_var.get()
            amount = float(self.amount_var.get())
            category = self.category_var.get()
            description = self.description_var.get()
            
            if not all([date, transaction_type, amount, category]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
                
            # Validate date format
            datetime.strptime(date, "%Y-%m-%d")
            
            transaction = {
                "id": len(self.transactions) + 1,
                "date": date,
                "type": transaction_type,
                "amount": amount,
                "category": category,
                "description": description
            }
            
            self.transactions.append(transaction)
            self.save_data()
            self.refresh_transaction_list()
            self.clear_inputs()
            self.update_summary()
            
            messagebox.showinfo("Success", "Transaction added successfully!")
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")
            
    def update_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a transaction to update")
            return
            
        try:
            item = self.tree.item(selected[0])
            transaction_date = item['values'][0]
            
            # Find the transaction to update
            for i, trans in enumerate(self.transactions):
                if (trans['date'] == transaction_date and 
                    trans['amount'] == float(item['values'][2]) and
                    trans['category'] == item['values'][3]):
                    
                    # Update with new values
                    self.transactions[i].update({
                        "date": self.date_var.get(),
                        "type": self.type_var.get(),
                        "amount": float(self.amount_var.get()),
                        "category": self.category_var.get(),
                        "description": self.description_var.get()
                    })
                    break
            
            self.save_data()
            self.refresh_transaction_list()
            self.clear_inputs()
            self.update_summary()
            
            messagebox.showinfo("Success", "Transaction updated successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error updating transaction: {str(e)}")
            
    def delete_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a transaction to delete")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this transaction?"):
            try:
                item = self.tree.item(selected[0])
                transaction_date = item['values'][0]
                transaction_amount = float(item['values'][2])
                transaction_category = item['values'][3]
                
                # Find and remove the transaction
                self.transactions = [trans for trans in self.transactions 
                                   if not (trans['date'] == transaction_date and 
                                          trans['amount'] == transaction_amount and
                                          trans['category'] == transaction_category)]
                
                self.save_data()
                self.refresh_transaction_list()
                self.update_summary()
                
                messagebox.showinfo("Success", "Transaction deleted successfully!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting transaction: {str(e)}")
    
    def load_transaction_for_edit(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            self.date_var.set(values[0])
            self.type_var.set(values[1])
            self.amount_var.set(str(values[2]))
            self.category_var.set(values[3])
            self.description_var.set(values[4])
            
            self.update_categories()
    
    def clear_inputs(self):
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.type_var.set("expense")
        self.amount_var.set("")
        self.category_var.set("")
        self.description_var.set("")
        self.update_categories()
        
    def refresh_transaction_list(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Sort transactions by date (newest first)
        sorted_transactions = sorted(self.transactions, key=lambda x: x['date'], reverse=True)
        
        # Add transactions to tree
        for trans in sorted_transactions:
            amount_str = f"${trans['amount']:.2f}"
            self.tree.insert("", tk.END, values=(
                trans['date'], trans['type'].title(), amount_str,
                trans['category'], trans['description']
            ))
        
        self.update_summary()
        
    def update_summary(self):
        if not self.transactions:
            self.summary_label.config(text="No transactions recorded")
            return
            
        total_income = sum(t['amount'] for t in self.transactions if t['type'] == 'income')
        total_expenses = sum(t['amount'] for t in self.transactions if t['type'] == 'expense')
        net_savings = total_income - total_expenses
        
        summary_text = f"Total Income: ${total_income:.2f} | Total Expenses: ${total_expenses:.2f} | Net Savings: ${net_savings:.2f}"
        self.summary_label.config(text=summary_text)
        
    def get_date_range(self, period):
        today = datetime.now()
        
        if period == "This Month":
            start = today.replace(day=1)
            return start, today
        elif period == "Last Month":
            start = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
            end = today.replace(day=1) - timedelta(days=1)
            return start, end
        elif period == "Last 3 Months":
            start = (today - timedelta(days=90))
            return start, today
        elif period == "This Year":
            start = today.replace(month=1, day=1)
            return start, today
        else:  # All Time
            return None, None
            
    def filter_transactions_by_period(self, period):
        start_date, end_date = self.get_date_range(period)
        
        if start_date is None:
            return self.transactions
            
        filtered = []
        for trans in self.transactions:
            trans_date = datetime.strptime(trans['date'], "%Y-%m-%d")
            if start_date <= trans_date <= end_date:
                filtered.append(trans)
                
        return filtered
        
    def generate_report(self):
        period = self.period_var.get()
        filtered_transactions = self.filter_transactions_by_period(period)
        
        if not filtered_transactions:
            self.report_text.delete(1.0, tk.END)
            self.report_text.insert(tk.END, f"No transactions found for {period}")
            return
            
        # Calculate totals
        income_total = sum(t['amount'] for t in filtered_transactions if t['type'] == 'income')
        expense_total = sum(t['amount'] for t in filtered_transactions if t['type'] == 'expense')
        net_savings = income_total - expense_total
        
        # Category breakdown
        income_by_category = defaultdict(float)
        expense_by_category = defaultdict(float)
        
        for trans in filtered_transactions:
            if trans['type'] == 'income':
                income_by_category[trans['category']] += trans['amount']
            else:
                expense_by_category[trans['category']] += trans['amount']
        
        # Generate report
        report = f"FINANCIAL REPORT - {period}\n"
        report += "=" * 50 + "\n\n"
        
        report += f"SUMMARY:\n"
        report += f"Total Income: ${income_total:.2f}\n"
        report += f"Total Expenses: ${expense_total:.2f}\n"
        report += f"Net Savings: ${net_savings:.2f}\n\n"
        
        if income_by_category:
            report += "INCOME BY CATEGORY:\n"
            for category, amount in sorted(income_by_category.items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / income_total) * 100 if income_total > 0 else 0
                report += f"  {category}: ${amount:.2f} ({percentage:.1f}%)\n"
            report += "\n"
        
        if expense_by_category:
            report += "EXPENSES BY CATEGORY:\n"
            for category, amount in sorted(expense_by_category.items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / expense_total) * 100 if expense_total > 0 else 0
                report += f"  {category}: ${amount:.2f} ({percentage:.1f}%)\n"
            report += "\n"
        
        report += "RECENT TRANSACTIONS:\n"
        recent_transactions = sorted(filtered_transactions, key=lambda x: x['date'], reverse=True)[:10]
        for trans in recent_transactions:
            report += f"  {trans['date']} | {trans['type'].title():<7} | ${trans['amount']:>8.2f} | {trans['category']:<15} | {trans['description']}\n"
        
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(tk.END, report)
        
    def export_to_csv(self):
        if not self.transactions:
            messagebox.showwarning("Warning", "No transactions to export")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ['date', 'type', 'amount', 'category', 'description']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    
                    writer.writeheader()
                    for trans in self.transactions:
                        writer.writerow({k: trans[k] for k in fieldnames})
                
                messagebox.showinfo("Success", f"Data exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {str(e)}")
                
    def show_monthly_trends(self):
        if not self.transactions:
            messagebox.showinfo("Info", "No data available for chart")
            return
            
        # Clear previous chart
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
            
        # Prepare data
        df = pd.DataFrame(self.transactions)
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.to_period('M')
        
        monthly_data = df.groupby(['month', 'type'])['amount'].sum().unstack(fill_value=0)
        
        # Create chart
        fig, ax = plt.subplots(figsize=(10, 6))
        
        months = [str(m) for m in monthly_data.index]
        income = monthly_data.get('income', [0] * len(months))
        expenses = monthly_data.get('expense', [0] * len(months))
        
        x = range(len(months))
        width = 0.35
        
        ax.bar([i - width/2 for i in x], income, width, label='Income', color='green', alpha=0.7)
        ax.bar([i + width/2 for i in x], expenses, width, label='Expenses', color='red', alpha=0.7)
        
        ax.set_xlabel('Month')
        ax.set_ylabel('Amount ($)')
        ax.set_title('Monthly Income vs Expenses')
        ax.set_xticks(x)
        ax.set_xticklabels(months, rotation=45)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def show_category_breakdown(self):
        if not self.transactions:
            messagebox.showinfo("Info", "No data available for chart")
            return
            
        # Clear previous chart
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
            
        # Prepare expense data
        expense_data = defaultdict(float)
        for trans in self.transactions:
            if trans['type'] == 'expense':
                expense_data[trans['category']] += trans['amount']
        
        if not expense_data:
            messagebox.showinfo("Info", "No expense data available")
            return
            
        # Create pie chart
        fig, ax = plt.subplots(figsize=(10, 8))
        
        categories = list(expense_data.keys())
        amounts = list(expense_data.values())
        
        colors = plt.cm.Set3(range(len(categories)))
        wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%', 
                                         startangle=90, colors=colors)
        
        ax.set_title('Expense Breakdown by Category', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def show_savings_trend(self):
        if not self.transactions:
            messagebox.showinfo("Info", "No data available for chart")
            return
            
        # Clear previous chart
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
            
        # Prepare data
        df = pd.DataFrame(self.transactions)
        df['date'] = pd.to_datetime(df['date'])
        df['amount_signed'] = df.apply(lambda row: row['amount'] if row['type'] == 'income' else -row['amount'], axis=1)
        df = df.sort_values('date')
        df['cumulative_savings'] = df['amount_signed'].cumsum()
        
        # Create line chart
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ax.plot(df['date'], df['cumulative_savings'], marker='o', linewidth=2, markersize=4)
        ax.axhline(y=0, color='red', linestyle='--', alpha=0.7)
        
        ax.set_xlabel('Date')
        ax.set_ylabel('Cumulative Savings ($)')
        ax.set_title('Savings Trend Over Time')
        ax.grid(True, alpha=0.3)
        
        # Format dates on x-axis
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def save_data(self):
        try:
            with open(self.data_file, 'w') as f:
                json.dump({"transactions": self.transactions}, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data: {str(e)}")
            
    def load_data(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.transactions = data.get("transactions", [])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")
            self.transactions = []

def main():
    root = tk.Tk()
    app = FinanceTracker(root)
    root.mainloop()

if __name__ == "__main__":
    main()