let currentUser = null;  // Start null
let chart=null;

window.addEventListener("DOMContentLoaded", async () => {
  try {
    const res = await fetch("http://localhost:5000/check-login", {
      method: "GET",
      credentials: "include"
    });

    const data = await res.json();
    if (!data.logged_in) {
      window.location.href = "finlog.html";
    } else {
      currentUser = data.username;  // ✅ FIXED: Save current user
      document.getElementById("welcome-user").textContent =` Welcome, ${currentUser}`;
      loadExpenses();
      showTotal();
    }

    const form = document.getElementById("expense-form");
    form.addEventListener("submit", addExpense);
  } catch (err) {
    console.error("Session check failed");
    window.location.href = "finlog.html";
  }
});

async function addExpense(e) {
  e.preventDefault();

  const amount = document.getElementById('amount').value;
  const category = document.getElementById('category').value;
  const date = document.getElementById('date').value;
  const note = document.getElementById('note').value;

  if (!amount || !category || !date) {
    alert("Please fill all fields.");
    return;
  }

  const expense = {
    amount: parseFloat(amount),
    category,
    date,
    note
  };

  try {
    await fetch('http://localhost:5000/expenses', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: "include",  // ✅ Important to include session
      body: JSON.stringify(expense)
    });

    document.getElementById('expense-form').reset();
    loadExpenses();
    showTotal();
  } catch (err) {
    console.error('Error adding.', err);
  }
}

async function loadExpenses() {
  const transactionsDiv = document.getElementById('transactions');
  transactionsDiv.innerHTML = '';

  try {
    const res = await fetch('http://localhost:5000/expenses', {
      method: 'GET',
      credentials: "include"  // ✅ Include credentials
    });

    const expenses = await res.json();
     drawChart(expenses);

    if (expenses.length === 0) {
      transactionsDiv.innerHTML = '<p>No expenses recorded yet.</p>';
      return;
    }

    expenses.reverse().forEach(exp => {
      const entry = document.createElement('div');
      entry.className = 'expense-entry';
      entry.innerHTML = `
        <strong>₹${exp.amount}</strong> - ${exp.category} on
        ${exp.date} ${exp.note ? `<br><em>Note: ${exp.note}</em> `: ""}
        <br>
        <button onclick="editExpense(${exp.id})">Edit</button>
        <button onclick="deleteExpense(${exp.id})">Delete</button>
        <hr>
      `;
      transactionsDiv.appendChild(entry);
    });
  } catch (err) {
    transactionsDiv.innerHTML = `<p style="color:red">Failed to load expenses</p>`;
    console.error(err);
  }
 
}

async function deleteExpense(id) {
  try {
    await fetch(`http://localhost:5000/expenses/${id}`, {
      method: 'DELETE',
      credentials: "include"
    });
    loadExpenses();
    showTotal();
  } catch (err) {
    console.error('Delete failed', err);
  }
}

async function editExpense(id) {
  const newAmount = prompt("New Amount:");
  const newNote = prompt("New Note (optional):");

  if (!newAmount) return;

  try {
    await fetch(`http://localhost:5000/expenses/${id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json'
      },
      credentials: "include",
      body: JSON.stringify({ amount: parseFloat(newAmount), note: newNote })
    });
    loadExpenses();
    showTotal();
  } catch (err) {
    console.error('Edit failed:', err);
  }
}

async function showTotal() {
  try {
    const res = await fetch("http://localhost:5000/total", {
      credentials: "include"
    });
    const data = await res.json();
    document.getElementById("total-expense").textContent = `Total: ₹${data.total}`;
  } catch (err) {
    console.error("Failed to fetch total", err);
  }
}

async function logout() {
  await fetch("http://localhost:5000/logout", {
    method: 'POST',
    credentials: "include"
  });
  localStorage.clear();
  window.location.href = "finlog.html";
}

function drawChart(expenses){
    const categories={};
    expenses.forEach(exp=>{
        if(!categories[exp.category]){
            categories[exp.category]=0;
        }
        categories[exp.category] +=exp.amount;
    })
    const labels=Object.keys(categories);
    const data=Object.values(categories);

    const ctx=document.getElementById('expenseChart').getContext('2d');
    if(chart) chart.destroy();
      chart=new Chart(ctx,{
        type:'pie',
        data:{
            labels,datasets:[{label:'Expenses by Category',
                data,backgroundColor:['#FF6384','#36A2EB','#FFCE56','#8A2BE2','#00C49F']
            }]
        },options:{
            responsive: true
        }
        
      });
}