// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

var dur_unit
function populateUnits(frm){
    console.log("Populating units...")
    const mappers = ["equipment_entry_planned","equipment_entry_unplanned","machine_entry_planned","machine_entry_unplanned"
        ,"equipment_status","machine_status"]
    mappers.map(v=>{
        cur_frm.get_field(v).grid.grid_rows.map(grd=>{
            grd.doc.dur_unit = frm.doc.dur_unit
            grd.refresh_field("dur_unit")
        })
    })
    Object.values(updatercallables).map(callable=>callable())
}

function setFilter(frm){
    const mappers = [

        ["activity_planning","equipment_entry_planned"],
    ["activity","equipment_entry_unplanned"],
    ["activity_planning","machine_entry_planned"],
    ["activity","machine_entry_unplanned"]

    ]
    mappers.map(v=>{
        frm.set_query(v[0], v[1], function () {
            return {
                filters: {
                    project:  cur_frm.doc.project||"_"
                }
            }
        });
    })
}

function calculateDuration(key,frm){
    var durationCalcualtor = {
        "Equipment Log Entry Planned": () => {
        }
    }
    durationCalcualtor[key]();
}


frappe.ui.form.on(
  "Equipment Status Entry",
  "equipment_status_add",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    /// var cur_start_time = d["start_time"];
    // console.log(cur_start_time);
    frappe.model.set_value(d.doctype, d.name, "duration", "0");
    // frappe.model.set_value(d.doctype, d.name, "end_time", "");
  }
);


frappe.ui.form.on("Equipment Log", "validate", function(frm) {
    if(frm.doc.type == "Machine"){
        if (((frm.doc.machine_entry_planned||[]).length == 0) && ((frm.doc.machine_entry_unplanned||[]).length == 0) ) {
            frappe.msgprint(__("Either a planned or unplanned machine entry is required."));
            frappe.validated = false;
        }
    }else{
        if (((frm.doc.equipment_entry_planned||[]).length == 0) && ((frm.doc.equipment_entry_unplanned||[]).length == 0) ) {
            frappe.msgprint(__("Either a planned or unplanned equipment entry is required."));
            frappe.validated = false;
        }
    }

});

//// Calculating Productivity
frappe.ui.form.on(
  "Machine Log Entry Planned",
  "done_amount",
  function (frm, cdt, cdn) {
    if (Hourly_Standard === "") {
      frappe.call({
        method: "frappe.client.get_list",
        args: {
          doctype: "Equipment Profile",
          fields: ["hourly_standard"],
          filters: {
            name: frm.doc.equipment,
          },
        },
        callback: function (dataQ) {
          Hourly_Standard = dataQ.message[0].hourly_standard;
          alert(JSON.stringify(dataQ.message[0].hourly_standard));
        },
      });
    }
    // alert('called')
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"].replace(":", ".");
    var cur_end_time = d["end_time"].replace(":", ".");
    var done_amount = d["done_amount"];
    var time_diff = Math.abs(
      parseFloat(cur_end_time) - parseFloat(cur_start_time)
    );
    //alert(time_diff)
    var calc = done_amount / time_diff;
    setTimeout(
      () => {
        var prod = (calc * 100) / Hourly_Standard;
        //alert('productivity is '+ prod)
        if ((prod||"") != "") {
          frappe.model.set_value(d.doctype, d.name, "productivity", prod);
        }
      },
      Hourly_Standard === "" ? 5000 : 1000
    );
  }
);
frappe.ui.form.on(
  "Machine Log Entry Unplanned",
  "done_amount",
  function (frm, cdt, cdn) {
    // alert('called')
    if (Hourly_Standard === "") {
      frappe.call({
        method: "frappe.client.get_list",
        args: {
          doctype: "Equipment Profile",
          fields: ["hourly_standard"],
          filters: {
            name: frm.doc.equipment,
          },
        },
        callback: function (dataQ) {
          Hourly_Standard = dataQ.message[0].hourly_standard;
          //alert(JSON.stringify(dataQ.message[0].hourly_standard))
        },
      });
    }
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"].replace(":", ".");
    var cur_end_time = d["end_time"].replace(":", ".");
    var done_amount = d["done_amount"];
    var time_diff = Math.abs(
      parseFloat(cur_end_time) - parseFloat(cur_start_time)
    );
    var calc = done_amount / time_diff;

    setTimeout(
      () => {
        var prod = (calc * 100) / Hourly_Standard;
        // alert('productivity is '+ prod)
        if ((prod||"") != "") {
          frappe.model.set_value(d.doctype, d.name, "productivity", prod);
        }
      },
      Hourly_Standard === "" ? 5000 : 1000
    );
  }
);

frappe.ui.form.on(
  "Equipment Log Entry Planned",
  "done_amount",
  function (frm, cdt, cdn) {
    // alert('called')
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"].replace(":", ".");
    var cur_end_time = d["end_time"].replace(":", ".");
    var done_amount = d["done_amount"];
    var haulage_distance = d["haulage_distance"];
    var standard = 0;
    if (haulage_distance === "0.5") standard = 7.7;
    else if (haulage_distance === "1") standard = 5.6;
    else if (haulage_distance === "1.5") standard = 4.4;
    else if (haulage_distance === "2") standard = 3.6;
    else if (haulage_distance === "2.5") standard = 3;
    else if (haulage_distance === "3") standard = 2.6;
    else if (haulage_distance === "3.5") standard = 2.3;
    else if (haulage_distance === "4") standard = 2.1;
    else if (haulage_distance === "5") standard = 1.7;
    else if (haulage_distance === "7") standard = 1.3;
    else if (haulage_distance === "10") standard = 0.9;
    else if (haulage_distance === "15") standard = 0.6;
    var time_diff = Math.abs(
      parseFloat(cur_end_time) - parseFloat(cur_start_time)
    );
    var calc = done_amount / time_diff;
    setTimeout(() => {
      var prod = (calc * 100) / standard;
      //alert('calc is '+ ((calc * 100) / standard))
      if ((prod||"") != "") {
        frappe.model.set_value(d.doctype, d.name, "productivity", prod);
      }
    }, 2000);
  }
);

frappe.ui.form.on(
  "Equipment Log Entry Unplanned",
  "done_amount",
  function (frm, cdt, cdn) {
    // alert('called')
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"].replace(":", ".");
    var cur_end_time = d["end_time"].replace(":", ".");
    var done_amount = d["done_amount"];
    var haulage_distance = d["haulage_distance"];
    var standard = 0;
    if (haulage_distance === "0.5") standard = 7.7;
    else if (haulage_distance === "1") standard = 5.6;
    else if (haulage_distance === "1.5") standard = 4.4;
    else if (haulage_distance === "2") standard = 3.6;
    else if (haulage_distance === "2.5") standard = 3;
    else if (haulage_distance === "3") standard = 2.6;
    else if (haulage_distance === "3.5") standard = 2.3;
    else if (haulage_distance === "4") standard = 2.1;
    else if (haulage_distance === "5") standard = 1.7;
    else if (haulage_distance === "7") standard = 1.3;
    else if (haulage_distance === "10") standard = 0.9;
    else if (haulage_distance === "15") standard = 0.6;
    var time_diff = Math.abs(
      parseFloat(cur_end_time) - parseFloat(cur_start_time)
    );
    var calc = done_amount / time_diff;
    setTimeout(() => {
      var prod = (calc * 100) / standard;
      //alert('calc is '+ ((calc * 100) / standard))
      if ((prod||"") != "") {
        frappe.model.set_value(d.doctype, d.name, "productivity", prod);
      }
    }, 2000);
  }
);

//////////

frappe.ui.form.on(
  "Equipment Status Entry",
  "end_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    console.log(cur_start_time);
    console.log(cur_end_time);
    if (
      typeof cur_start_time !== "undefined" &&
      typeof cur_end_time !== "undefined"
    ) {
      var time_diff = Math.abs(
        parseFloat(cur_end_time) - parseFloat(cur_start_time)
      );
      console.log(time_diff);
      var durationC = Math.ceil(time_diff / (1000 * 3600 * 24));
      frappe.model.set_value(d.doctype, d.name, "duration", time_diff);
    }
  }
);
var Hourly_Standard = "";
frappe.ui.form.on("Equipment Log", {
  refresh: function (frm) {
    if (frm.doc.type != "Machine") {
      frm.toggle_display("machine_entry_planned", false);
      frm.toggle_display("machine_planned_activity", false);
      frm.toggle_display("machine_entry_unplanned", false);
      frm.toggle_display("machine_unplanned_activity", false);
      frm.toggle_display("machine_status", false);
      frm.toggle_display("section_break2", false);
    } else {
      frm.toggle_display("equipment_entry_planned", false);
      frm.toggle_display("equipment_planned_activity", false);
      frm.toggle_display("equipment_entry_unplanned", false);
      frm.toggle_display("equipment_unplanned_activity", false);
      frm.toggle_display("equipment_status", false);
      frm.toggle_display("status_break", false);
    }
    setFilter(frm)
  },
  project: function (frm){
      setFilter(frm)
  }
});
var planned = new Array();
var unplanned = new Array();
var status = new Array();
//var machinerate = 0;
frappe.ui.form.on("Equipment Log", "equipment_contract", function (frm) {
  if ((frm.doc.equipment_contract || "").length >0) {
    if ((frm.doc.report_date || "") !== "") {
      frappe.call({
        "method": "frappe.client.get_list",
        args: {
          doctype: "Equipment Contract",
          fields: ["equipment_profile", "rate"],
          filters: {
            name: frm.doc.equipment_contract
          }
        },
          callback: function (data) {
              //alert(JSON.stringify(data))
              //machinerate = data.message[0].rate;
              // console.log(data.message[0].equipment_profile)
              /*
                            frappe.model.set_value(
                  frm.doctype,
                  frm.docname,
                  "equipment"
                  // data.message[0].equipment_profile
              );
              //

               */
              frappe.call({
                  method: "frappe.client.get_list",
                  args: {
                      doctype: "Equipment Profile",
                      fields: ["hourly_standard"],
                      filters: {
                          name: data.message[0].equipment_profile,
                      },
                  },
                  callback: function (dataQ) {
                      Hourly_Standard = dataQ.message[0].hourly_standard;
                      //alert(JSON.stringify(dataQ.message[0].hourly_standard))
                  },
              });

              //
              //alert(data.hourly_standard)
              if (frm.doc.type == "Machine") {
                  frappe.call({
                      method: "frappe.client.get_list",
                      args: {
                          doctype: "Equipment Log",
                          fields: ["name"],
                          filters: {
                              equipment: frm.doc.equipment,
                              report_date: frm.doc.report_date,
                          },
                      },
                      callback: function (data2) {
                          // console.log(data2.message)
                          if (typeof data2.message != "undefined") {
                              for (var i = 0; i < data2.message.length; i++) {
                                  //
                                  frappe.call({
                                      method: "frappe.client.get_list",
                                      args: {
                                          doctype: "Machine Log Entry Planned",
                                          fields: ["start_time", "end_time"],
                                          filters: {
                                              parent: data2.message[i].name,
                                          },
                                          parent: "Equipment Log"
                                      },
                                      callback: function (data3) {
                                          // console.log(data3)
                                          if (typeof data3.message != "undefined") {
                                              planned.push(data3.message);
                                              refresh_field("planned")
                                          }
                                          //console.log(planned);
                                      },
                                  });
                                  frappe.call({
                                      method: "frappe.client.get_list",
                                      args: {
                                          doctype: "Machine Log Entry Unplanned",
                                          fields: ["start_time", "end_time"],
                                          filters: {
                                              parent: data2.message[i].name,
                                          },
                                          parent: "Equipment Log"
                                      },
                                      callback: function (data4) {
                                          // console.log(data3)
                                          if (typeof data4.message != "undefined") {
                                              unplanned.push(data4.message);
                                              refresh_field("unplanned")
                                          }
                                          // console.log(unplanned);
                                      },
                                  });
                                  frappe.call({
                                      method: "frappe.client.get_list",
                                      args: {
                                          doctype: "Equipment Status Entry",
                                          fields: ["start_time", "end_time"],
                                          filters: {
                                              parent: data2.message[i].name,
                                          },
                                          parent: "Equipment Log"
                                      },
                                      callback: function (data5) {
                                          // console.log(data3)
                                          if (typeof data5.message != "undefined") {
                                              status.push(data5.message);
                                              refresh_field("status")
                                          }
                                          // console.log(status);
                                      },
                                  });
                                  //
                              }
                          }
                      },
                  });
                  //+////
              } else {
                  //++/////
                  frappe.call({
                      method: "frappe.client.get_list",
                      args: {
                          doctype: "Equipment Log",
                          fields: ["name"],
                          filters: {
                              equipment: frm.doc.equipment,
                              report_date: frm.doc.report_date,
                          },
                      },
                      callback: function (data2) {
                          // console.log(data2.message)
                          if (typeof data2.message != "undefined") {
                              for (var i = 0; i < data2.message.length; i++) {
                                  //
                                  frappe.call({
                                      method: "frappe.client.get_list",
                                      args: {
                                          doctype: "Equipment Log Entry Planned",
                                          fields: ["start_time", "end_time"],
                                          filters: {
                                              parent: data2.message[i].name,
                                          },
                                          parent: "Equipment Log"
                                      },
                                      callback: function (data3) {
                                          // console.log(data3)
                                          // planned=data3.message;
                                          // console.log(planned);
                                          if (typeof data3.message != "undefined")
                                              planned.push(data3.message);
                                          //console.log("pl "+planned);
                                      },
                                  });
                                  frappe.call({
                                      method: "frappe.client.get_list",
                                      args: {
                                          doctype: "Equipment Log Entry Unplanned",
                                          fields: ["start_time", "end_time"],
                                          filters: {
                                              parent: data2.message[i].name,
                                          },
                                          parent: "Equipment Log"
                                      },
                                      callback: function (data4) {
                                          // console.log(data3)
                                          if (typeof data4.message != "undefined")
                                              unplanned.push(data4.message);
                                          // console.log("unp "+unplanned);
                                      },
                                  });
                                  frappe.call({
                                      method: "frappe.client.get_list",
                                      args: {
                                          doctype: "Equipment Status Entry",
                                          fields: ["start_time", "end_time"],
                                          filters: {
                                              parent: data2.message[i].name,
                                          },
                                          parent: "Equipment Log"
                                      },
                                      callback: function (data5) {
                                          // console.log(data3)
                                          if (typeof data5.message != "undefined")
                                              status.push(data5.message);
                                          // console.log("st  "+status);
                                      },
                                  });
                                  //
                              }
                          }
                      },
                  });
                  //+////
              }




          },
      });




    } else {
      if (typeof frm.doc.equipment != "undefined")
        frm.set_value("equipment", "");
      frm.set_value("equipment_contract", "");
      if (typeof frm.doc.driver != "undefined") frm.set_value("driver", "");
      // msgprint("Please Set date before you proceed","Set Date")
    }
  }
});


frappe.ui.form.on("Equipment Log", "plate", function (frm) {
  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Equipment Movement",
      fields: "driver",
      filters: {
        plate_number: cur_frm.doc.plate,
      },
      fieldname: [
        "driver"
      ],
    },
    callback: function (data) {
      
      if (data.message) {
        if (data.message.length > 0) {
          frappe.call({
        method: "frappe.client.get",
        args: {
          doctype: "Employee",
          name: data.message[0].driver,
        },
        callback(r) {
          if (r.message) {
            frm.set_value("driver", r.message.employee_name);
          }
        }
      });
        }
        
      }
    
    }
  });
});




///
frappe.ui.form.on("Equipment Log", {
  equipment_contract: function (frm) {
    if ((frm.doc.equipment_contract||"") != "") {
      populateUnits(frm)
      console.log("++" + typeof frm.doc.equipment_contract);
      frappe.call({
        method: "frappe.client.get_list",
        args: {
          doctype: "Equipment Log",
          filters: {
            report_date: frm.doc.report_date,
            equipment_contract: frm.doc.equipment_contract,
          },
          fieldname: ["driver"],
        },
        callback: function (r) {
          //console.log(r);
          
          if (r.message.length > 0) {
            frm.set_value("driver", r.message[0].driver);
            refresh_field("driver");
            msgprint(
              "Existing Equipment log found on this date for this equipment : " +
              r.message[0].name,
              "Duplicate log Entry"
            );
            frm.set_value("equipment_contract", "");
            refresh_field("equipment_contract");
          }
        },
      });
    }
  },
});

///

frappe.ui.form.on("Equipment Log", {
  report_date: function (frm) {
    frm.set_value("equipment_contract", "");
    refresh_field("equipment_contract");
  },
});

frappe.ui.form.on("Equipment Log", {
  type: function (frm) {
    if (frm.doc.type === "Machine") {
      frm.toggle_display("equipment_entry_planned", false);
      frm.toggle_display("equipment_planned_activity", false);
      frm.toggle_display("equipment_entry_unplanned", false);
      frm.toggle_display("equipment_unplanned_activity", false);
      frm.toggle_display("equipment_status", false);
      frm.toggle_display("status_break", false);

      // Machine display toggle_display

      frm.toggle_display("machine_entry_planned", true);
      frm.toggle_display("machine_planned_activity", true);
      frm.toggle_display("machine_entry_unplanned", true);
      frm.toggle_display("machine_unplanned_activity", true);
      frm.toggle_display("machine_total_planned", true);
      frm.toggle_display("machine_total_unplanned", true);
      frm.toggle_display("machine_status", true);
      frm.toggle_display("section_break2", true);
    } else {
      frm.toggle_display("equipment_entry_planned", true);
      frm.toggle_display("equipment_planned_activity", true);
      frm.toggle_display("equipment_entry_unplanned", true);
      frm.toggle_display("equipment_unplanned_activity", true);
      frm.toggle_display("equipment_status", true);
      frm.toggle_display("status_break", true);

      // Machine display toggle_display

      frm.toggle_display("machine_entry_planned", false);
      frm.toggle_display("machine_planned_activity", false);
      frm.toggle_display("machine_entry_unplanned", false);
      frm.toggle_display("machine_unplanned_activity", false);
      frm.toggle_display("machine_total_planned", false);
      frm.toggle_display("machine_total_unplanned", false);
      frm.toggle_display("machine_status", false);
      frm.toggle_display("section_break2", false);
    }
  },
});

frappe.ui.form.on("Machine Log Entry Planned", {
  done_amount: function (frm) {
    var total = 0;
    frm.doc.machine_entry_planned.forEach(function (m) {
      total += parseInt(m.done_amount);
    });
    frm.set_value("machine_total_planned", total);
    refresh_field("machine_total_planned");
  },
});
/// Validation Start
/// equip planned
frappe.ui.form.on(
  "Equipment Log Entry Planned",
  "equipment_entry_planned_add",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    // console.log(cur_start_time);
    //frappe.model.set_value(d.doctype, d.name, "start_time", "");
    frappe.model.set_value(d.doctype, d.name, "end_time", "");
  }
);

frappe.ui.form.on(
  "Equipment Log Entry Planned",
  "start_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "end_time", "");
    }
  }
);

frappe.ui.form.on(
  "Equipment Log Entry Planned",
  "end_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "activity_planning", "");
    }
  }
);

frappe.ui.form.on(
  "Equipment Log Entry Planned",
  "activity_planning",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    var cur_end_time = d["end_time"];
    if (
      typeof d["activity_planning"] != "undefined" &&
      d["activity_planning"] != ""
    ) {
      if (planned.length > 0) {
        console.log(planned);
        for (var i = 0; i < planned.length; i++) {
          /*
                        console.log(cur_start_time)
                        console.log(planned[i][0].start_time)
                        console.log(planned[i][0].end_time)*/
          // if(cur_start_time>=planned[i][0].start_time && cur_start_time<=planned[i][0].end_time )
          if (
            cur_start_time < planned[i][0].end_time &&
            planned[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              planned[i][0].start_time +
              "\nEnd time : " +
              planned[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
      if (typeof unplanned != "undefined") {
        for (var i = 0; i < unplanned.length; i++) {
          /* console.log(cur_start_time)
                console.log(unplanned[i][0].start_time)
                console.log(unplanned[i][0].end_time)*/
          //if(cur_start_time>=unplanned[i][0].start_time && cur_start_time<=unplanned[i][0].end_time ){
          // (Timestamps[i].start < Timestamps[j].end) && (Timestamps[j].start < Timestamps[i].end)
          if (
            cur_start_time < unplanned[i][0].end_time &&
            unplanned[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              unplanned[i][0].start_time +
              "\nEnd time : " +
              unplanned[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
      if (typeof status != "undefined") {
        for (var i = 0; i < status.length; i++) {
          if (
            cur_start_time < status[i][0].end_time &&
            status[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              status[i][0].start_time +
              "\nEnd time : " +
              status[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
    }
  }
);

/// Equip Unplanned

frappe.ui.form.on(
  "Equipment Log Entry Unplanned",
  "equipment_entry_unplanned_add",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    // console.log(cur_start_time);
    //frappe.model.set_value(d.doctype, d.name, "start_time", "");
    frappe.model.set_value(d.doctype, d.name, "end_time", "");
  }
);

frappe.ui.form.on(
  "Equipment Log Entry Unplanned",
  "start_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "end_time", "");
    }
  }
);

frappe.ui.form.on(
  "Equipment Log Entry Unplanned",
  "end_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "activity", "");
    }
  }
);

frappe.ui.form.on(
  "Equipment Log Entry Unplanned",
  "activity",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (typeof d["activity"] != "undefined" && d["activity"] != "") {
      if (typeof planned != "undefined") {
        for (var i = 0; i < planned.length; i++) {
          if (
            cur_start_time < planned[i][0].end_time &&
            planned[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              planned[i][0].start_time +
              "\nEnd time : " +
              planned[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
      if (typeof unplanned != "undefined") {
        for (var i = 0; i < unplanned.length; i++) {
          if (
            cur_start_time < unplanned[i][0].end_time &&
            unplanned[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              unplanned[i][0].start_time +
              "\nEnd time : " +
              unplanned[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
      if (typeof status != "undefined") {
        for (var i = 0; i < status.length; i++) {
          if (
            cur_start_time < status[i][0].end_time &&
            status[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              status[i][0].start_time +
              "\nEnd time : " +
              status[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
    }
  }
);

//Equip Status
//to commit
frappe.ui.form.on(
  "Equipment Status Entry",
  "equipment_status_add",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    // console.log(cur_start_time);
    //frappe.model.set_value(d.doctype, d.name, "start_time", "");
    frappe.model.set_value(d.doctype, d.name, "end_time", "");
  }
);
frappe.ui.form.on(
  "Equipment Status Entry",
  "start_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "end_time", "");
    }
  }
);

frappe.ui.form.on(
  "Equipment Status Entry",
  "end_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "status", "");
    }
  }
);

frappe.ui.form.on("Equipment Status Entry", "status", function (frm, cdt, cdn) {
  var d = locals[cdt][cdn];
  var cur_start_time = d["start_time"];
  var cur_end_time = d["end_time"];
  if (typeof d["status"] != "undefined" && d["status"] != "") {
    if (typeof planned != "undefined") {
      for (var i = 0; i < planned.length; i++) {
        if (
          cur_start_time < planned[i][0].end_time &&
          planned[i][0].start_time < cur_end_time
        ) {
          frappe.model.set_value(d.doctype, d.name, "start_time", "");
          msgprint(
            "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
            planned[i][0].start_time +
            "\nEnd time : " +
            planned[i][0].end_time,
            "Duplicate log Entry"
          );
        }
      }
    }
    if (typeof unplanned != "undefined") {
      for (var i = 0; i < unplanned.length; i++) {
        if (
          cur_start_time < unplanned[i][0].end_time &&
          unplanned[i][0].start_time < cur_end_time
        ) {
          frappe.model.set_value(d.doctype, d.name, "start_time", "");
          msgprint(
            "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
            unplanned[i][0].start_time +
            "\nEnd time : " +
            unplanned[i][0].end_time,
            "Duplicate log Entry"
          );
        }
      }
    }
    if (typeof status != "undefined") {
      for (var i = 0; i < status.length; i++) {
        if (
          cur_start_time < status[i][0].end_time &&
          status[i][0].start_time < cur_end_time
        ) {
          frappe.model.set_value(d.doctype, d.name, "start_time", "");
          msgprint(
            "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
            status[i][0].start_time +
            "\nEnd time : " +
            status[i][0].end_time,
            "Duplicate log Entry"
          );
        }
      }
    }
  }
});

/// Validation End
///Machine validation start

/// Validation Start
/// equip planned
frappe.ui.form.on(
  "Machine Log Entry Planned",
  "machine_entry_planned_add",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    // console.log(cur_start_time);
    //frappe.model.set_value(d.doctype, d.name, "start_time", "");
    frappe.model.set_value(d.doctype, d.name, "end_time", "");
  }
);

frappe.ui.form.on(
  "Machine Log Entry Planned",
  "start_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "end_time", "");
    }
  }
);

frappe.ui.form.on(
  "Machine Log Entry Planned",
  "end_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "activity_planning", "");
    }
  }
);

frappe.ui.form.on(
  "Machine Log Entry Planned",
  "activity_planning",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    console.log(planned);
    if (
      typeof d["activity_planning"] != "undefined" &&
      d["activity_planning"] != ""
    ) {
      if (typeof planned != "undefined") {
        for (var i = 0; i < planned.length; i++) {
          if (
            cur_start_time < planned[i][0].end_time &&
            planned[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              planned[i][0].start_time +
              "\nEnd time : " +
              planned[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
      if (typeof unplanned != "undefined") {
        for (var i = 0; i < unplanned.length; i++) {
          if (
            cur_start_time < unplanned[i][0].end_time &&
            unplanned[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              unplanned[i][0].start_time +
              "\nEnd time : " +
              unplanned[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
      if (typeof status != "undefined") {
        for (var i = 0; i < status.length; i++) {
          if (
            cur_start_time < status[i][0].end_time &&
            status[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              status[i][0].start_time +
              "\nEnd time : " +
              status[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
    }
  }
);

/// Equip Unplanned

frappe.ui.form.on(
  "Machine Log Entry Unplanned",
  "machine_entry_unplanned_add",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    // console.log(cur_start_time);
    //frappe.model.set_value(d.doctype, d.name, "start_time", "");
    frappe.model.set_value(d.doctype, d.name, "end_time", "");
  }
);

frappe.ui.form.on(
  "Machine Log Entry Unplanned",
  "start_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "end_time", "");
    }
  }
);

frappe.ui.form.on(
  "Machine Log Entry Unplanned",
  "end_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "activity", "");
    }
  }
);

frappe.ui.form.on(
  "Machine Log Entry Unplanned",
  "activity",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (typeof d["activity"] != "undefined" && d["activity"] != "") {
      if (typeof planned != "undefined") {
        for (var i = 0; i < planned.length; i++) {
          if (
            cur_start_time < planned[i][0].end_time &&
            planned[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              planned[i][0].start_time +
              "\nEnd time : " +
              planned[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
      if (typeof unplanned != "undefined") {
        for (var i = 0; i < unplanned.length; i++) {
          if (
            cur_start_time < unplanned[i][0].end_time &&
            unplanned[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              unplanned[i][0].start_time +
              "\nEnd time : " +
              unplanned[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
      if (typeof status != "undefined") {
        for (var i = 0; i < status.length; i++) {
          if (
            cur_start_time < status[i][0].end_time &&
            status[i][0].start_time < cur_end_time
          ) {
            frappe.model.set_value(d.doctype, d.name, "start_time", "");
            msgprint(
              "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
              status[i][0].start_time +
              "\nEnd time : " +
              status[i][0].end_time,
              "Duplicate log Entry"
            );
          }
        }
      }
    }
  }
);

//Equip Status
frappe.ui.form.on(
  "Equipment Status Entry",
  "machine_status_add",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    // console.log(cur_start_time);
    //frappe.model.set_value(d.doctype, d.name, "start_time", "");
    frappe.model.set_value(d.doctype, d.name, "end_time", "");
  }
);
frappe.ui.form.on(
  "Equipment Status Entry",
  "start_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "end_time", "");
    }
  }
);

frappe.ui.form.on(
  "Equipment Status Entry",
  "end_time",
  function (frm, cdt, cdn) {
    var d = locals[cdt][cdn];
    var cur_start_time = d["start_time"];
    var cur_end_time = d["end_time"];
    if (cur_start_time != "") {
      frappe.model.set_value(d.doctype, d.name, "status", "");
    }
  }
);

frappe.ui.form.on("Equipment Status Entry", "status", function (frm, cdt, cdn) {
  var d = locals[cdt][cdn];
  var cur_start_time = d["start_time"];
  var cur_end_time = d["end_time"];
  if (typeof d["status"] != "undefined" && d["status"] != "") {
    if (typeof planned != "undefined") {
      for (var i = 0; i < planned.length; i++) {
        if (
          cur_start_time < planned[i][0].end_time &&
          planned[i][0].start_time < cur_end_time
        ) {
          frappe.model.set_value(d.doctype, d.name, "start_time", "");
          msgprint(
            "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
            planned[i][0].start_time +
            "\nEnd time : " +
            planned[i][0].end_time,
            "Duplicate log Entry"
          );
        }
      }
    }
    if (typeof unplanned != "undefined") {
      for (var i = 0; i < unplanned.length; i++) {
        if (
          cur_start_time < unplanned[i][0].end_time &&
          unplanned[i][0].start_time < cur_end_time
        ) {
          frappe.model.set_value(d.doctype, d.name, "start_time", "");
          msgprint(
            "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
            unplanned[i][0].start_time +
            "\nEnd time : " +
            unplanned[i][0].end_time,
            "Duplicate log Entry"
          );
        }
      }
    }
    if (typeof status != "undefined") {
      for (var i = 0; i < status.length; i++) {
        if (
          cur_start_time < status[i][0].end_time &&
          status[i][0].start_time < cur_end_time
        ) {
          frappe.model.set_value(d.doctype, d.name, "start_time", "");
          msgprint(
            "Existing Equipment log found Please check your start and end time Existing log Detail - Start time : " +
            status[i][0].start_time +
            "\nEnd time : " +
            status[i][0].end_time,
            "Duplicate log Entry"
          );
        }
      }
    }
  }
});

/// Validation End

/// Machine validation end

//

frappe.ui.form.on("Machine Log Entry Unplanned", {
  done_amount: function (frm) {
    var total = 0;
    frm.doc.machine_entry_unplanned.forEach(function (m) {
      total += parseInt(m.done_amount);
    });
    frm.set_value("machine_total_unplanned", total);
  },
});

const updatercallables = {}


const mini_tracker = [   ["equipment_entry_planned","Equipment Log Entry Planned"],
    ["equipment_entry_unplanned","Equipment Log Entry Unplanned"],
    ["machine_entry_planned","Machine Log Entry Planned"],
    ["machine_entry_unplanned","Machine Log Entry Unplanned"],
    ["equipment_status","Equipment Status Entry"],
    ["machine_status","Equipment Status Entry"]
]
mini_tracker.map(value => {
    frappe.ui.form.on(value[1],`${value[0]}_remove`, function(frm, cdt,cdn) {
        delete updatercallables[value[0]];
    })
    frappe.ui.form.on(value[1],`${value[0]}_add`, function (frm, cdt, cdn) {
        var doc = locals[cdt][cdn];
        doc.dur_unit = frm.doc.dur_unit
        frm.refresh_field(value[0])
        updatercallables[value[0]] = function(){ manipulateTime(frm,cdt,cdn) }
    })
    function manipulateTime(frm, cdt, cdn){
        var doc = locals[cdt][cdn];
        var start = null;
        var end = null;
        if((doc.start_time||"").length > 0){
            start = new Date(doc.start_time)
        }
        if((doc.end_time||"").length > 0){
            end = new Date(doc.end_time)
        }
        if((start != null) && (end != null)){
            if(end.getTime() < start.getTime()){
                doc.end_time = "";
                frm.refresh_field(value[0]);
                frappe.throw(`Start time should be older than end time. ${value[1]}`)
            }else{
                var raw_dur = end.getTime() - start.getTime();
                var duration = 0;
                if((frm.doc.dur_rate||"") != ""){
                    switch (frm.doc.dur_unit) {
                        case "Hourly":{
                            duration = (raw_dur/(1000*60*60));
                            break;
                        }
                        case "Daily":{
                            duration = (raw_dur / (1000*60*60*24));
                            break;
                        }
                        case "Weekly":{
                            duration = (raw_dur / (1000*60*60*24*7));
                            break;
                        }
                        case "Monthly":{
                            duration = (raw_dur / (1000*60*60*24*7*4));
                            break;
                        }
                        case "Yearly":{
                            duration = (raw_dur / (1000*60*60*24*365));
                            break;
                        }
                    }
                    doc.duration = duration.toFixed(2)
                    doc.cost = (doc.duration * frm.doc.dur_rate).toFixed(2)
                    frm.refresh_field(value[0]);
                }else{
                    doc.end_time = "";
                    frm.refresh_field(value[0]);
                    frappe.throw("Set an Equipment Contract before continuing.")
                }
            }
        }
    }
    frappe.ui.form.on(value[1], {
        start_time: function (frm, cdt, cdn) {
            manipulateTime(frm,cdt,cdn)
        },
        end_time:function(frm, cdt, cdn) {
            manipulateTime(frm,cdt,cdn)
        }
    })
})
