// Copyright (c) 2017, Zoorya Technologies and contributors
// For license information, please see license.txt


function setFilter(mfrm) {
  console.log("trying")
  mfrm.set_query("role", "manpower", function () {
    return {
      filters: {
        project:  ["in",["_",cur_frm.doc.project]]
      }
    }
  });
}

function fill_one_table(data, fields, fldname, frm){
  if((frm.doc[fldname]||[]).length == 0){
    $.each(data, function (i, d) {
      const c = frm.add_child(fldname);
      fields.map(fld=>{c[fld] = data[i][fld]})
      refresh_field(fldname);
      frm.layout.refresh_sections();
    })
  }

}


function fill_data(frm){
  if((frm.doc.activity||"").length>0){
    frappe.call({
      method: "frappe.client.get",
      args: {
        doctype: "Activity Item",
        filters: {
          name: frm.doc.activity,
        },
      },
      callback: function (data) {
        if (data) {
          data = data.message;
          if (data) {

            frm.set_value("activity_description", data.description);
            frm.set_value("unit", data.unit);
            frm.set_value("unit_rate", data.unit_rate);

            fill_one_table(data['equipment_standard']||[],["eq_type","unit","qty"], "equipment_planning",frm )
            fill_one_table(data['manpower_standard']||[],["mp_type","unit","qty"], "manpower",frm )
            fill_one_table(data['material_standard']||[],["mat_type","unit","unit_price","qty"], "material",frm )

            $.each(data.overhead_standard, function (i, d) {
              var c = frm.add_child("overhead_costs");
              c.title = data.overhead_standard[i].title;
              c.amount = data.overhead_standard[i].amount;
            });
            refresh_field("overhead_costs");
            frm.layout.refresh_sections();
          }
        }
      },
    });
  }

}




frappe.ui.form.on("Activity Planning", {
  refresh: function (frm) {
    table_fetch_activities(frm);
    setFilter(frm);
    frm.add_custom_button("Do smtg", function(){
      frappe.confirm("Are you sure you know what you're doing?", function (){
        frappe.msgprint("Congratulations you're a developer now")
      }, function () {

      })
    }, "Okay");

  },
  activity: function (frm) {
    fill_data(frm)
  },
  project: function (frm) { //overhead
    refresh_field("manpower")
    setFilter(frm)
  },
  manpower: function (frm) {
    refresh_field("manpower")
    setFilter(frm)
  },
  contract_quantity: function (frm) {
    fetch_contract_value(frm);
  },
  custom_contract_amount: function (frm) {
    fetch_contract_value(frm)
  }
});


frappe.ui.form.on("Manpower Activity Planning", {
  refresh: function (frm){
    setFilter(frm)
  },
  onload: function (frm) {
    frm.set_query("role", "manpower", function (doc) {
      return {
        filters: {
          project: ["in",["_"]]
        }
      }
    });
  }
})

frappe.ui.form.on("Activity Planning", {
  working_days: function (frm) {
    var working_days = frm.doc.working_days;
    var contract_quantity = frm.doc.contract_quantity;

    if (
      typeof working_days !== "undefined" &&
      typeof contract_quantity !== "undefined"
    ) {
      var daily_load = Number(contract_quantity) / Number(working_days);
      frm.set_value("daily_load", daily_load);
      refresh_field("daily_load");
    }
  },
});


function timeManipulator(frm) {
  if ((frm.doc.end_date || "").length > 0) {
    var endDate = new Date(frm.doc.end_date).getTime();
    if ((frm.doc.start_date || "").length > 0) {
      var startDate = new Date(frm.doc.start_date).getTime()
      if (endDate < startDate) {
        frm.set_value("end_date", "");
        refresh_field("end_date");
        frappe.throw(__('End Date can not be set to before the Start Date.'))
      }
    } else {
      if ((frm.doc.working_days || "").length > 0) {
        var d = new Date(endDate - (Number(frm.doc.working_days) * (1000 * 60 * 60 * 24)))
        frm.set_value("start_date", d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate());
        refresh_field("start_date");
      }
    }
  }
}

frappe.ui.form.on("Activity Planning", {
  contract_quantity: function (frm) {
    var working_days = frm.doc.working_days;
    var contract_quantity = frm.doc.contract_quantity;
    var unit_rate = frm.doc.unit_rate;

    if (
      typeof working_days !== "undefined" &&
      typeof contract_quantity !== "undefined"
    ) {
      var daily_load = Number(contract_quantity) / Number(working_days);
      frm.set_value("daily_load", daily_load);
      refresh_field("daily_load");
    }

    if (
      typeof unit_rate !== "undefined" &&
      typeof contract_quantity !== "undefined"
    ) {
      var contract_amount = Number(contract_quantity) * Number(unit_rate);
      frm.set_value("contract_amount", contract_amount);
      refresh_field("contract_amount");
    }
  },
  end_date: function (frm){
    timeManipulator(frm)
  },
  working_days: function (frm) {
    timeManipulator(frm)
  },
  start_date: function (frm) {
    timeManipulator(frm)
  }
});


/*

frappe.ui.form.on(
  "Equipment Activity Planning",
  "equipment_type",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var contract = d["equipment_type"];
    if ((contract || "").length > 0) {
          frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "Equipment Contract",
        fields: ["equipment_profile"],
        filters: {
          name: contract,
        },
      },
      callback: function (data) {
        frappe.model.set_value(
          d.doctype,
          d.name,
          "equipment_type",
          data.message[0].equipment_profile
        );
      },
    });
    }

  }
);

*/







frappe.ui.form.on("Activity Planning", {
  unit_rate: function (frm) {
    var unit_rate = frm.doc.unit_rate;
    var contract_quantity = frm.doc.contract_quantity;

    if (
      typeof unit_rate !== "undefined" &&
      typeof contract_quantity !== "undefined"
    ) {
      var contract_amount = Number(contract_quantity) * Number(unit_rate);
      frm.set_value("contract_amount", contract_amount);
      refresh_field("contract_amount");
    }
  },
});

var total_act = 0;
function table_fetch_activities(frm) {
  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Activity Entry",
      fields: ["activity", "amount"],
      filters: {
        activity: cur_frm.doc.name,
      },
      limit_page_length: 5,
      parent:"Daily Entry"
    },
    callback: function (res) {
      console.log(res);
      total_act = 0;
      $.each(res.message, function (i, d) {
        console.log(res.message[i].amount);
        total_act += res.message[i].amount;
      });

      console.log(total_act);
      var ta = total_act;
      var activity_progress = 0;

      activity_progress = total_act / cur_frm.doc.contract_quantity;
      activity_progress = activity_progress * 100;

      total_act = total_act * cur_frm.doc.working_unit_rate;
      frm.set_value("actual_price", total_act);
      refresh_field("actual_price");

      frm.set_value("activity_progress", activity_progress || 0);
      refresh_field("activity_progress");

      var estimated_income = 0;
      var actual_income = 0;
      var income_variance = 0;
      var rate_variation = 0;

      rate_variation = cur_frm.doc.unit_rate - cur_frm.doc.working_unit_rate;
      estimated_income = rate_variation * cur_frm.doc.contract_quantity;

      actual_income = rate_variation * ta;
      income_variance = estimated_income - actual_income;
      if (income_variance < 0) {
        console.log("The project is at risk");
        actual_income = 0;
      }
      var variance = 0;
      var contract_amount =
        cur_frm.doc.contract_quantity * cur_frm.doc.unit_rate;
      variance = contract_amount - cur_frm.doc.actual_price;

      frm.set_value("estimated_income", estimated_income);
      refresh_field("estimated_income");
      frm.set_value("actual_income", actual_income);
      refresh_field("actual_income");
      frm.set_value("income_variance", income_variance);
      refresh_field("income_variance");
      frm.set_value("variance", variance);
      refresh_field("variance");
    },
  });
}

// actual_price  variance  contract_amount
frappe.ui.form.on("Activity Planning", {
  actual_price: function (frm) {
    var contract_amount = frm.doc.contract_amount;
    var actual_price = frm.doc.actual_price;
    // if((typeof unit_rate !== 'undefined') && (typeof contract_quantity !== 'undefined')) {
    // var variance = Number(contract_amount) - Number(actual_price)
    // frm.set_value('variance', variance);
    // refresh_field('variance');

    if (cur_frm.doc.variance < 0) {
      cur_frm.doc.variance;
      //to do change color to Red
      console.log("project is taking a lot of resource");
    }
  }
});

frappe.ui.form.on(
  "Equipment Activity Planning",
  "hour",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var hour = d["hour"];

    var working_days = frm.doc.working_days;
    var daily_work_hour = frm.doc.daily_work_hour;
    if ((working_days || null) > 0) {
      var daily_equipment_hour = hour / working_days;
    frappe.model.set_value(
      d.doctype,
      d.name,
      "daily_load",
      daily_equipment_hour
    );
    } else {
      frappe.model.set_value(
        d.doctype,
        d.name,
        "hour",
        ""
      );
      frappe.throw(__("Working Days is required!"))
    }
    

  }
);

function fetch_contract_value(frm) {
  console.log("so we are here and what ever...");

  if (cur_frm.doc.is_custom_contract_amount) {
    console.log('con_amt: ', cur_frm.doc.contract_amount)
    console.log('cus_con_amt:' , cur_frm.doc.custom_contract_amount || 1)
    console.log('calc: ', (cur_frm.doc.contract_amount / cur_frm.doc.custom_contract_amount || 1) * 100)
    var weight =
      (cur_frm.doc.contract_amount / cur_frm.doc.custom_contract_amount || 1) * 100;
      console.log(weight)
    frm.set_value("activity_weight", weight);
    refresh_field("activity_weight");
  } else {
    //get all equipment movement
    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "Construction Project",
        fields: "contract_amount",
        filters: {
          name: cur_frm.doc.project,
        },
        fieldname: [],
      },
      callback: function (data) {
        console.log('con_amt: ', cur_frm.doc.contract_amount)
        console.log('cus_con_amt:' , data.message[0].contract_amount)
        console.log('calc: ', (cur_frm.doc.contract_amount / data.message[0].contract_amount) * 100)
    
        var weight =
          (cur_frm.doc.contract_amount / data.message[0].contract_amount || 1) * 100;
        frm.set_value("activity_weight", weight);
        refresh_field("activity_weight");
      },
    });
  }
}


frappe.ui.form.on("Material Activity Planning", {
  mat_type: function(frm, cdt,cdn){
    const d = locals[cdt][cdn];
    frappe.call({
      method: "frappe.client.get_value",
      args: {
        doctype: "Item Price",
        filters: { item_code: d.mat_type },
        fieldname: ["price_list_rate"]
      },
      callback: function (data) {
        if (data.message.price_list_rate) {
          const unitprice = data.message.price_list_rate;
          frappe.model.set_value(
              d.doctype,
              d.name,
              "unit_price",
              unitprice
          );
        } else {
          frappe.new_doc("Item Price", {
            item_code: d.mat_type
          }, doc => {
            doc.item_code = d.mat_type
          });
          frappe.show_alert({
            message: __("The Item you select doesn't have Item Price, Create one for it in the dialog"),
            indicator: 'orange'
          }, 10);
        }
      },
    });

  }
})