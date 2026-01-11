import json, os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, NumericProperty, BooleanProperty
from kivy.lang import Builder
from kivy.animation import Animation

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KV_FILE = os.path.join(BASE_DIR, "finance.kv")
DATA_FILE = os.path.join(BASE_DIR, "data.json")

Builder.load_file(KV_FILE)

class FinanceItem(BoxLayout):
    description = StringProperty("")
    amount = NumericProperty(0.0)

    def request_remove(self):
        if self.parent:
            anim = Animation(opacity=0, d=0.3)
            anim.bind(on_complete=lambda *args: self.parent.remove_task_safe(self))
            anim.start(self)

class MainLayout(BoxLayout):
    balance = NumericProperty(0.0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.load_data()
        self.animate_cards_in()

    def animate_cards_in(self):
        for child in self.ids.entries_list.children + self.ids.expenses_list.children:
            child.opacity = 0
            Animation(opacity=1, d=0.5).start(child)

    def add_entry(self, desc, amount):
        try:
            amount = float(amount)
            if desc.strip() and amount > 0:
                item = FinanceItem(description=desc, amount=amount)
                item.opacity = 0
                self.ids.entries_list.add_widget(item, index=0)
                Animation(opacity=1, d=0.3).start(item)
                self.save_data(entry={"description": desc, "amount": amount})
                self.update_balance()
                self.ids.entry_desc.text = ""
                self.ids.entry_amount.text = ""
        except ValueError:
            print("Valor inválido!")

    def add_expense(self, desc, amount):
        try:
            amount = float(amount)
            if desc.strip() and amount > 0:
                item = FinanceItem(description=desc, amount=-amount)
                item.opacity = 0
                self.ids.expenses_list.add_widget(item, index=0)
                Animation(opacity=1, d=0.3).start(item)
                self.save_data(expense={"description": desc, "amount": amount})
                self.update_balance()
                self.ids.expense_desc.text = ""
                self.ids.expense_amount.text = ""
        except ValueError:
            print("Valor inválido!")

    def remove_task_safe(self, task):
        try:
            if task in self.ids.entries_list.children:
                self.ids.entries_list.remove_widget(task)
            elif task in self.ids.expenses_list.children:
                self.ids.expenses_list.remove_widget(task)
            self.save_data_reload()
            self.update_balance()
        except Exception as e:
            print(f"Erro ao remover: {e}")

    def update_balance(self):
        total = sum(child.amount for child in self.ids.entries_list.children)
        total += sum(child.amount for child in self.ids.expenses_list.children)
        self.balance = total
        self.ids.balance_label.color = (0,0.6,0,1) if self.balance>=0 else (0.8,0,0,1)
        self.ids.balance_label.text = f"Saldo: R$ {self.balance:.2f}"

    def save_data(self, entry=None, expense=None):
        data = {"entries": [], "expenses": []}
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE,"r",encoding="utf-8") as f:
                    data = json.load(f)
            except:
                data = {"entries": [], "expenses": []}
        if entry: data["entries"].append(entry)
        if expense: data["expenses"].append(expense)
        with open(DATA_FILE,"w",encoding="utf-8") as f:
            json.dump(data,f,ensure_ascii=False,indent=4)

    def save_data_reload(self):
        data = {"entries": [], "expenses": []}
        for child in self.ids.entries_list.children:
            data["entries"].append({"description": child.description,"amount": child.amount})
        for child in self.ids.expenses_list.children:
            data["expenses"].append({"description": child.description,"amount": -child.amount})
        with open(DATA_FILE,"w",encoding="utf-8") as f:
            json.dump(data,f,ensure_ascii=False,indent=4)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE,"r",encoding="utf-8") as f:
                    data = json.load(f)
                    for e in data.get("entries",[]):
                        item = FinanceItem(description=e["description"],amount=e["amount"])
                        self.ids.entries_list.add_widget(item)
                    for ex in data.get("expenses",[]):
                        item = FinanceItem(description=ex["description"],amount=-ex["amount"])
                        self.ids.expenses_list.add_widget(item)
                    self.update_balance()
            except:
                print("Erro ao carregar data.json")

class FinanceApp(App):
    dark_mode = BooleanProperty(False)

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode

    def build(self):
        return MainLayout()

if __name__=="__main__":
    print("Rodando Finance App Pro Final...")
    FinanceApp().run()
