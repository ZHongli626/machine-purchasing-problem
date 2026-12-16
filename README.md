# Machine purchasing problem

How many machines of each type should you buy to get exactly the required number of machines and spend the entire budget? The solver finds example combinations of whole-number quantities that meets both conditions.

For example, suppose you need 9 machines and have a budget of 105. The four types cost 5, 10, 15, and 20 per machine. Buying 3, 2, 2, and 2 machines respectively gives you 9 machines for exactly 105.

### Requirements

Use Python 3.9 or newer to run the source files. Both the solver and the desktop interface use only the Python standard library. [requirements.txt](requirements.txt) contains no third-party packages, so you can skip `pip install`.

The desktop interface also needs `tkinter`. On Windows, include **Tcl/Tk and IDLE** when installing Python. To check that Tk works, run `python -m tkinter` in PowerShell. A small demo window should open.

### Desktop interface

Run this command from the `machine-purchasing-problem` folder to open the form.

```powershell
python gui.py
```

Enter the number of machines, the budget, and up to ten whole-number prices, then select **Calculate**. Use `0` or leave a price field blank to skip that type. By default, every priced type requires at least one machine. Select **Allow zero purchases for priced types** to make those types optional.

Each result row lists the quantities in price-field order. A result matches both the exact machine count and the exact budget.

### Command line

To solve the example without Tk, run this command from the same folder.

```powershell
python solver.py --total-machines 9 --budget 105 --prices 5 10 15 20
```

### Example equations

5 * x1 + 10 * x2 + 15 * x3 + 20 * x4 = 105
x1 + x2 + x3 + x4 = 9
x1, x2, x3, x4 are natural numbers
