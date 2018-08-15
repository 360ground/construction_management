// Copyright (c) 2017, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Activity Planning', {
  refresh: function (frm) {
    table_fetch_activities(frm);
  }
});


frappe.ui.form.on("Activity Planning", {
  working_days: function (frm) {
    var working_days = frm.doc.working_days;
    var contract_quantity = frm.doc.contract_quantity;

    if ((typeof working_days !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
      var daily_load = Number(contract_quantity) / Number(working_days)
      frm.set_value('daily_load', daily_load);
      refresh_field('daily_load');
    }
  }
});

frappe.ui.form.on("Activity Planning", {
  contract_quantity: function (frm) {
    var working_days = frm.doc.working_days;
    var contract_quantity = frm.doc.contract_quantity;
    var unit_rate = frm.doc.unit_rate;

    if ((typeof working_days !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
      var daily_load = Number(contract_quantity) / Number(working_days)
      frm.set_value('daily_load', daily_load);
      refresh_field('daily_load');
    }

    if ((typeof unit_rate !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
      var contract_amount = Number(contract_quantity) * Number(unit_rate)
      frm.set_value('contract_amount', contract_amount);
      refresh_field('contract_amount');
    }

  }
});


frappe.ui.form.on("Activity Planning", {
  unit_rate: function (frm) {
    console.log("this is it");
    var unit_rate = frm.doc.unit_rate;
    var contract_quantity = frm.doc.contract_quantity;

    if ((typeof unit_rate !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
      var contract_amount = Number(contract_quantity) * Number(unit_rate)
      frm.set_value('contract_amount', contract_amount);
      refresh_field('contract_amount');
    }
  }
});


var total_act = 0;
function table_fetch_activities(frm) {

frappe.call({ method:"frappe.client.get_list",
  args:{
    doctype: "Activity Entry",
    fields: ["activity", "amout"],
    filters:{
      activity: cur_frm.doc.name
    },
    limit_page_length: 5
  },
      callback: function(res){ 
        // console.log(res);

        $.each(res.message, function (i, d) {
          console.log(res.message[i].amout)
          total_act +=res.message[i].amout;

					// 
        })
        console.log(total_act);
        frm.set_value('actual_price', total_act);
        refresh_field('actual_price');
       }
});


}
// actual_price  variance  contract_amount
frappe.ui.form.on("Activity Planning", {


  actual_price: function (frm) {
    var contract_amount = frm.doc.contract_amount;
    var actual_price = frm.doc.actual_price;
    // if((typeof unit_rate !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
    var variance = Number(contract_amount) - Number(actual_price)
    frm.set_value('variance', variance);
    refresh_field('variance');

    if (cur_frm.doc.variance < 0) {
      cur_frm.doc.variance
      //to do change color to Red
      console.log("project is taking a lot of resource");
    }
    // }
  }
});



frappe.ui.form.on("Equipment Activity Planning", "hour", function (frm, cdt, cdn) {
  var d = locals[cdt][cdn];
  var hour = d["hour"];
  var working_days = frm.doc.working_days;
  var daily_work_hour = frm.doc.daily_work_hour;
  var daily_equipment_hour = hour / working_days;

  frappe.model.set_value(d.doctype, d.name, "daily_load", daily_equipment_hour);
});



