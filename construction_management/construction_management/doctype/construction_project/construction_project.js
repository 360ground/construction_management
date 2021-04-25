// Copyright (c) 2017, Zoorya Technologies and contributors
// For license information, please see license.txt

function round(num, decimalPlaces = 0) {
  var p = Math.pow(10, decimalPlaces);
  return Math.round(num * p) / p;
}

const format = function (val) {
  return (
      val.toFixed(2).toString().replace(/\B(?=(?=\d*\.)(\d{3})+(?!\d))/g, ',')
  );
};


function time_details_calculator(frm){
  frappe.call({
    method: 'frappe.client.get_list',
    args: {
      doctype: "Project Time Extension",
      fields: ["new_deadline"],
      order_by: "new_deadline desc",
      filter: {"project":frm.doc.name},
      limit_page_length:1
    },
    callback: function(data){
      if(data){
        data = data.message || []
        var lastext = frm.doc.expected_end_date;
        if(data.length > 0){
          lastext = data[0].new_deadline
        }
        frm.set_value("revised_completion_date", lastext)
        const currenddate = frm.doc.expected_end_date;
        const cur_dur = (frm.doc.contract_duration || 0)
        var start = new Date(
            currenddate.replace(/(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3")
        );
        var end = new Date(
            lastext.replace(/(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3")
        );
        var exindays = Math.ceil(Math.abs(end.getTime() - start.getTime())/ (1000 * 3600 * 24));
        frm.set_value("granted_extension", exindays)
        frm.set_value("total_contract_period", exindays+cur_dur)

        var contract_duration = exindays+cur_dur;
        start = new Date().getTime();
        var time_diff = Math.abs(end.getTime() - start);
        var time_diff_days = Math.ceil(time_diff / (1000 * 60 * 60 * 24));
        var prog = ((contract_duration - time_diff_days) * 100) / contract_duration;
        var timediff = (contract_duration - time_diff_days)
        if (!isNaN(prog)) {
          frm.set_value("percent_completed", prog);
          frm.set_value("percent_remaining", 100-(prog || 0));
          frm.set_value("complete_in_days", timediff)
          frm.set_value("remaining_in_days", contract_duration -timediff)
        }
        else {
          frm.set_value("percent_completed", 0);
          frm.set_value("percent_remaining", 0);

        }

      }
    }
  });
}


frappe.ui.form.on("Construction Project", {
  refresh: function (frm) {
    //fetch_activity_planning(frm);

    frappe.call({
      method:"mini_finance_query",
      doc:frm.doc, // place doc here
      callback:function (data) {
        frm.clear_table("mini_financials");
        data = data.message
        if(data != null){
          console.log("hie")
          const values = [data.full,data.previous,data.today, data.todate]
          const income = values.reduce((acc,curr)=>{acc.push((round(curr[0]||0,2)));return acc},[])
          income.push(...[((income[0] - income[3])), (round(((income[0] - income[3]) / income[0])*100,2)||0).toString()+"%"])
          const expense = values.reduce((acc,curr)=>{acc.push((round(curr[1]||0,2)));return acc},[])
          expense.push(...[((expense[0] - expense[3])), (round(((expense[0] - expense[3]) / (expense[0]))*100,2)||0).toString()+"%"])
          const profit_loss = values.reduce((acc,curr)=>{acc.push((round(curr[2]||0,2)));return acc},[])
          profit_loss.push(...[((profit_loss[0] - profit_loss[3])),(round(((profit_loss[0] - profit_loss[3]) / (profit_loss[0]))*100,2)||0).toString()+"%"])
          const profit_margin = values.reduce((acc,curr)=>{acc.push((round((curr[3]||0)*100,2)||0).toString()+"%");return acc},[])
          profit_margin.push(...[(round(((profit_loss[0] - profit_loss[3]) / (income[0] - income[3]))*100,2)||0).toString()+"%" , "-"])
          const renders = {
            "Income (ETB)": income,
            "Expense (ETB)": expense,
            "Profit/Loss (ETB)": profit_loss,
            "Profit/Loss Margin": profit_margin
          };
          Object.keys(renders).map(key=>{
            var data = renders[key];
            var f = frm.add_child("mini_financials")
            f.description = key;
            if(typeof data[0] == "number") {f.contract =  format(data[0])} else {f.contract =  data[0]}
            if(typeof data[1] == "number") {f.previous =  format(data[1])} else {f.previous =  data[1]}
            if(typeof data[2] == "number") {f.today =  format(data[2])} else {f.today =  data[2]}
            if(typeof data[3] == "number") {f.todate =  format(data[3])} else {f.todate =  data[3]}
            if(typeof data[4] == "number") {f.remaining =  format(data[4])} else {f.remaining =  data[4]}
            if(typeof data[5] == "number") {f.progress =  format(data[5])} else {f.progress =  data[5]}
          })
          refresh_field("mini_financials")
        }
      }
    });
    time_details_calculator(frm)
  },
  validate: function(frm){
    if (new Date(frm.doc.actual_end_date).getTime() < new Date(frm.doc.actual_start_date).getTime()) {
      frm.set_value("actual_end_date","")
      frappe.throw(__("Actual end date should be greater than actual start date!"));
      validated = false;
    }

    if (new Date(frm.doc.expected_end_date).getTime() < new Date(frm.doc.expected_start_date).getTime()) {
      frm.set_value("expected_end_date","")
      frappe.throw(__("Expected end date should be greater than expected start date!"));
      validated = false;
    }
  }
});


function calculateprogress() {} /* ... */ /*},
  // object with timestamp-value pairs
  start: startDate
  end: endDate      // Date objects
	},
	countLabel: 'Level',
	discreteDomains: 0  // default: 1
	colors: ['#ebedf0', '#c0ddf9', '#73b3f3', '#3886e1', '#17459e'],
				// Set of five incremental colors,
				// preferably with a low-saturation color for zero data;
				// def: ['#ebedf0', '#c6e48b', '#7bc96f', '#239a3b', '#196127']
  });*/ /*

let data = {
    dataPoints: {
        "1426744959": 20,
        "1463673055": 113,
        "1476892421": 57,
        // ...
    },
    start: startDate, // a JS date object
    end: endDate
}
let chart = new Chart("#heatmap", {
    type: 'heatmap',
    data: data,
});

*/ ///////////////////

/*frappe.ui.form.on('Construction Project', {
	contract_amount: function(frm) {
    var cont_amnt=frm.doctype.contract_amount;
	}
});*/

//////////////////

/*let heatmap = new frappe.Chart("#heatmap", {
	type: 'heatmap',
	title: "Monthly Distribution",
	data: {
	dataPoints: {
		'1524064033': 8, */
frappe.ui.form.on(
  "Construction Project",
  {
    expected_start_date: function (frm) {
      var expected_start_date = frm.doc.expected_start_date;
      var expected_end_date = frm.doc.expected_end_date;
      if (
        typeof expected_start_date !== "undefined" &&
        typeof expected_end_date !== "undefined"
      ) {
        var start = new Date(
          expected_start_date.replace(/(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3")
        );
        var end = new Date(
          expected_end_date.replace(/(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3")
        );
        var time_diff = Math.abs(end.getTime() - start.getTime());
        var contract_duration = Math.ceil(time_diff / (1000 * 3600 * 24));
        frm.set_value("contract_duration", contract_duration);
        refresh_field("contract_duration");
      }
    },
  }
);
var globaldailyentries = 0;
var globalactiveactivites = 0;
var totalentry = 0;

frappe.ui.form.on("Construction Project", {
  expected_end_date: function (frm) {
    var expected_start_date = frm.doc.expected_start_date;
    var expected_end_date = frm.doc.expected_end_date;
    if (
      typeof expected_start_date !== "undefined" &&
      typeof expected_end_date !== "undefined"
    ) {
      var start = new Date(
        expected_start_date.replace(/(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3")
      );
      var end = new Date(
        expected_end_date.replace(/(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3")
      );
      var time_diff = Math.abs(end.getTime() - start.getTime());
      var contract_duration = Math.ceil(time_diff / (1000 * 3600 * 24));
      frm.set_value("contract_duration", contract_duration);
      refresh_field("contract_duration");
    }
  },
  // console.log("========  GNA CALL ==========");
  //calculatevariance(frm);
});

frappe.ui.form.on(
  "Human Resource Request",
  "monthly_salary",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var monthly_salary = d["monthly_salary"];
    if (typeof monthly_salary !== "undefined") {
      var daily_payment = monthly_salary / 30;
      frappe.model.set_value(d.doctype, d.name, "daily_payment", daily_payment);
    }
  }
);

frappe.ui.form.on(
  "Human Resource Request",
  "daily_payment",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var daily_payment = d["daily_payment"];
    if (typeof daily_payment !== "undefined") {
      var monthly_salary = daily_payment * 30;
      frappe.model.set_value(
        d.doctype,
        d.name,
        "monthly_salary",
        monthly_salary
      );
    }
  }
);

/*function fetch_activity_planning(frm) {
	//get all equipment movement

	frappe.call({
		method: 'frappe.client.get_list',
		args: {
			doctype: "Activity Planning",
			"permissions": [
  {
   "amend": 0, 
   "apply_user_permissions": 0, 
   "cancel": 1, 
   "create": 1, 
   "delete": 1, 
   "email": 1, 
   "export": 1, 
   "if_owner": 0, 
   "import": 0, 
   "permlevel": 0, 
   "print": 1, 
   "read": 1, 
   "report": 1, 
   "role": "System Manager", 
   "set_user_permissions": 0, 
   "share": 1, 
   "submit": 1, 
   "write": 1
  }
], 
"fields": "activity_progress, activity_weight, actual_price",
			filters: {
				project: cur_frm.doc.project_name
			},
			fieldname: [
        ]
		},
		callback: function (data) {
      // console.log(data);
      var prog = 0;
      var expense = 0;
      var prj_variance=cur_frm.doc.contract_amount;
      $.each(data.message, function (i,d){
        console.log(data.message[i]);
        var product = data.message[i].activity_progress * data.message[i].activity_weight / 100;
        prog += product;
        expense += data.message[i].actual_price;
        prj_variance -= data.message[i].actual_price;
        console.log(product);
      })
      console.log(prog);
      console.log("variance " + prj_variance);
      frm.set_value('percent_completed', prog);
      refresh_field('percent_completed');
      frm.set_value('project_variance', prj_variance);
      refresh_field('project_variance');
      frm.set_value('expenses', expense);
      refresh_field('expenses');
		}
	});
}*/

