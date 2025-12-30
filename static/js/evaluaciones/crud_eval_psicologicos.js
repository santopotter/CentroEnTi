$(document).ready(function () {
  recuperar_establecimiento();
  recuperar_gestion();

  $("#loading").hide();
  $("#miTabla").hide();
  $("#Agregaradir").hide();

  let tabla = null; // instancia de DataTable

  $("#form_listantecedentes").on("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(document.querySelector("form"));
    const establecimiento = formData.get("idestablecimiento");
    const gestion = formData.get("gestion");

    const data = { establecimiento, gestion };

    $("#Agregaradir").show();

    $.ajax({
      type: "POST",
      url: "/listado_eval_psico",
      data: JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();

        if (!data.estudiantes || !Array.isArray(data.estudiantes)) {
          alert("?? No se encontraron registros de estudiantes.");
          $("#tablaEstudiantes").hide();
          return;
        }

        const arregloEstudiantes = data.estudiantes;
        const tbody = $("#tablaEstudiantes tbody");
        tbody.empty();

        arregloEstudiantes.forEach(item => {
          const claseFila = obtenerClaseEstado(item.estado_psico);
          const fila = `
            <tr class="${claseFila}">
              <td>${item.nombre_completo}</td>
              <td>${item.rut}</td>
              <td>${item.fecnacimiento}</td>
              <td>${item.nacionalidad}</td>
              <td>
                <button class="btn btn-info btn-sm btn-ver-estudiante" data-id="${item.id_estudiante}">Ver</button>
                <button class="btn btn-primary btn-sm btn-agregar-estudiante" data-id="${item.id_estudiante}">Agregar</button>
                <button class="btn btn-warning btn-sm btn-editar-estudiante" data-id="${item.id_estudiante}">Editar</button>
                <button class="btn btn-danger btn-sm btn-eliminar-estudiante" data-id="${item.id_estudiante}">Eliminar</button>
              </td>
            </tr>`;
          tbody.append(fila);
        });

        if (tabla) {
          // Si ya existe, actualizar datos
          tabla.clear().rows.add($("#tablaEstudiantes tbody tr")).draw();
        } else {
          // Primera vez: inicializar DataTable
          tabla = $('#tablaEstudiantes').DataTable({
            pageLength: 5,
            lengthChange: false,
            language: {
              search: "?? Buscar:",
              paginate: {
                previous: "??",
                next: "??"
              },
              zeroRecords: "No se encontraron estudiantes.",
              info: "Mostrando _START_ a _END_ de _TOTAL_",
              infoEmpty: "Sin registros"
            }
          });
        }

        $("#tablaEstudiantes").show();
      },
      error: function () {
        $("#loading").hide();
        alert("Error al obtener estudiantes.");
      }
    });
  });
function recuperar_establecimiento() {
  $.ajax({
    type: "POST",
    url: "/nombre_establecimiento",
    data: JSON.stringify({}),
    contentType: "application/json; charset=UTF-8",
    dataType: "json",
    beforeSend: function () {
      $("#loading").removeClass("d-none");
    },
    success: function (data) {
      $("#loading").addClass("d-none");

      if (data.status === "ok") {
        const lista = data.establecimiento;
        $("#idestablecimiento").empty();
        $("#idestablecimiento").append(`<option value="">-- Seleccione una opción --</option>`);

        lista.forEach(item => {
          $("#idestablecimiento").append(
            `<option value="${item.id_establecimiento}">${item.nombre}</option>`
          );
        });

        // ?? controlar seg�n la sesi�n
        if (userEstablecimientoId && userEstablecimientoId !== "null" && parseInt(userEstablecimientoId) > 0) {
          $("#idestablecimiento").val(userEstablecimientoId);
          $("#idestablecimiento").prop("disabled", true); // bloquear solo si > 0
        } else {
          $("#idestablecimiento").prop("disabled", false); // admin o id_establecimiento=0
        }

      } else {
        alert("Error al obtener establecimientos: " + data.mensaje);
      }
    },
    error: function () {
      alert("Error al conectar con el servidor (establecimientos)");
    }
  });
}
  function obtenerClaseEstado(valor) {
  if (valor === null || valor === undefined) {
    return ""; // sin clase (blanco)
  }

  switch (parseInt(valor)) {
    case 0:
      return "table-danger";   // rojo
    case 1:
      return "table-warning";  // amarillo
    case 2:
      return "table-success";  // verde
    default:
      return "";
  }
}


function recuperar_gestion()
{
   $.ajax({
      type: "POST",
      url: "/recuperar_gestion",
      data:  JSON.stringify({}),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").removeClass("d-none"); 
      },
      success: function (data) {
        $("#loading").addClass("d-none");
        if (data.status === "ok") {
          const lista = data.gestion;
          $("#gestion").empty();  
          $("#gestion").append(`<option value="">-- Seleccione una opción --</option>`);
          lista.forEach((item) => {
               $("#gestion").append(`<option value="${item.gestion}">${item.gestion}</option>`);
          });
        } else {
          alert("Error no se obtuvo datos: " + data.mensaje);
        }
      },
      error: function (jqXHR) {
       

        if (jqXHR.status === 401) {
          alert("Credenciales inválidas");
        } else {
          alert("Error de red o servidor");
        }
      }
    });
}



  function cargarModalevaluaciones(url, titulo) {
    $("#modalEstudianteLabel").text(titulo);
    $("#modalEstudianteBody").html("<p class='text-center'>Cargando...</p>");
    $("#modalEstudiante").modal("show");

    $.get(url, function (data) {
      $("#modalEstudianteBody").html(data);

      // Agregar evaluación
      $("#formAgregarpsico").off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);
          const data = {
            id_estudiante: formData.get("id"),
            rut: formData.get("rut"),
            gestion: formData.get("gestion"),
            rut_evaluador: formData.get("rut_evaluador"),
            fecha_evaluacion: formData.get("fecha_evaluacion"),
            rut_proceso: formData.get("rut_proceso"),
            semestre: formData.get("semestre"),
            fecha_proceso: formData.get("fecha_proceso"),
            edad_social: formData.get("edad_social"),
            edad_cronol: formData.get("edad_cronol"),
            reev_w: formData.get("reev_w"),
            psd_a: formData.get("psd_a"),
            psd_b: formData.get("psd_b"),
            pscca_a: formData.get("pscca_a"),
            pscca_b: formData.get("pscca_b"),
            psctda_a: formData.get("psctda_a"),
            psctda_b: formData.get("psctda_b"),
            pscoc_a: formData.get("pscoc_a"),
            pscoc_b: formData.get("pscoc_b"),
            cit_punt: formData.get("cit_punt"),
            cit_per: formData.get("cit_per"),
            cit_desc: formData.get("cit_desc"),
            cit_diag: formData.get("cit_diag"),
            cv_punt: formData.get("cv_punt"),
            cv_per: formData.get("cv_per"),
            cv_desc: formData.get("cv_desc"),
            cv_diag: formData.get("cv_diag"),
            ve_punt: formData.get("ve_punt"),
            ve_per: formData.get("ve_per"),
            ve_desc: formData.get("ve_desc"),
            ve_diag: formData.get("ve_diag"),
            rf_punt: formData.get("rf_punt"),
            rf_per: formData.get("rf_per"),
            rf_desc: formData.get("rf_desc"),
            rf_diag: formData.get("rf_diag"),
            mt_punt: formData.get("mt_punt"),
            mt_per: formData.get("mt_per"),
            mt_desc: formData.get("mt_desc"),
            mt_diag: formData.get("mt_diag"),
            vp_punt: formData.get("vp_punt"),
            vp_per: formData.get("vp_per"),
            vp_desc: formData.get("vp_desc"),
            vp_diag: formData.get("vp_diag"),
            ca_punt: formData.get("ca_punt"),
            ca_per: formData.get("ca_per"),
            ca_desc: formData.get("ca_desc"),
            ca_diag: formData.get("ca_diag"),
            cat: formData.get("cat"),
            rp_punt: formData.get("rp_punt"),
            rp_per: formData.get("rp_per"),
            rp_desc: formData.get("rp_desc"),
            rp_diag: formData.get("rp_diag"),
            cc_punt: formData.get("cc_punt"),
            cc_per: formData.get("cc_per"),
            cc_desc: formData.get("cc_desc"),
            cc_diag: formData.get("cc_diag"),
            an_punt: formData.get("an_punt"),
            an_per: formData.get("an_per"),
            an_desc: formData.get("an_desc"),
            an_diag: formData.get("an_diag"),
            mr_punt: formData.get("mr_punt"),
            mr_per: formData.get("mr_per"),
            mr_desc: formData.get("mr_desc"),
            mr_diag: formData.get("mr_diag"),
            rd_punt: formData.get("rd_punt"),
            rd_per: formData.get("rd_per"),
            rd_desc: formData.get("rd_desc"),
            rd_diag: formData.get("rd_diag"),
            cl_punt: formData.get("cl_punt"),
            cl_per: formData.get("cl_per"),
            cl_desc: formData.get("cl_desc"),
            cl_diag: formData.get("cl_diag"),
            voc_punt: formData.get("voc_punt"),
            voc_per: formData.get("voc_per"),
            voc_desc: formData.get("voc_desc"),
            voc_diag: formData.get("voc_diag"),
            bal_punt: formData.get("bal_punt"),
            bal_per: formData.get("bal_per"),
            bal_desc: formData.get("bal_desc"),
            bal_diag: formData.get("bal_diag"),
            rv_punt: formData.get("rv_punt"),
            rv_per: formData.get("rv_per"),
            rv_desc: formData.get("rv_desc"),
            rv_diag: formData.get("rv_diag"),
            ri_punt: formData.get("ri_punt"),
            ri_per: formData.get("ri_per"),
            ri_desc: formData.get("ri_desc"),
            ri_diag: formData.get("ri_diag"),
            bs_punt: formData.get("bs_punt"),
            bs_per: formData.get("bs_per"),
            bs_desc: formData.get("bs_desc"),
            bs_diag: formData.get("bs_diag"),
            ari_punt: formData.get("ari_punt"),
            ari_per: formData.get("ari_per"),
            ari_desc: formData.get("ari_desc"),
            ari_diag: formData.get("ari_diag"),
            inf_punt: formData.get("inf_punt"),
            inf_per: formData.get("inf_per"),
            inf_desc: formData.get("inf_desc"),
            inf_diag: formData.get("inf_diag"),
            hab_con: formData.get("hab_con"),
            hab_soc: formData.get("hab_soc"),
            hab_pra: formData.get("hab_pra"),
            icapmot_punt: formData.get("icapmot_punt"),
            icapmot_desc: formData.get("icapmot_desc"),
            icapsoc_punt: formData.get("icapsoc_punt"),
            icapsoc_desc: formData.get("icapsoc_desc"),
            icapper_punt: formData.get("icapper_punt"),
            icapper_desc: formData.get("icapper_desc"),
            icapdia_punt: formData.get("icapdia_punt"),
            icapdia_desc: formData.get("icapdia_desc"),
            psicotda: formData.get("psicotda"),
            evtda: formData.get("evtda"),
            tr_punt: formData.get("tr_punt"),
            tr_comp: formData.get("tr_comp"),
            ta_punt: formData.get("ta_punt"),
            ta_comp: formData.get("ta_comp"),
            o_punt: formData.get("o_punt"),
            o_desc: formData.get("o_desc"),
            o_comp: formData.get("o_comp"),
            c_desc: formData.get("c_desc"),
            c_punt: formData.get("c_punt"),
            c_comp: formData.get("c_comp"),
            tot_punt: formData.get("tot_punt"),
            tot_desc: formData.get("tot_desc"),
            tot_comp: formData.get("tot_comp"),
            con_desc: formData.get("con_desc"),
            con_punt: formData.get("con_punt"),
            con_comp: formData.get("con_comp"),
            var_comp: formData.get("var_comp"),
            var_desc: formData.get("var_desc"),
            var_punt: formData.get("var_punt"),
            tmta_desc: formData.get("tmta_desc"),
            tmta_time: formData.get("tmta_time"),
            tmtb_desc: formData.get("tmtb_desc"),
            tmtb_time: formData.get("tmtb_time"),
            obser_psi: formData.get("obser_psi"),
            tda: formData.get("tda"),
            tipologia:formData.get("tipologia"),
            fortalezas: formData.get("fortalezas"),
            debilidades: formData.get("debilidades"),
            fun_pie: formData.get("fun_pie"),
            sugerencia: formData.get("sugerencia"),
            evapaicog: formData.get("evapaicog"),
            puntaje: formData.get("puntaje"),
            evapaicog_b: formData.get("evapaicog_b"),
            puntaje_b: formData.get("puntaje_b"),            
            estado_psico: formData.get("estado_psico"),
            errores_tmta: formData.get("errores_tmta"),
            errores_tmtb: formData.get("errores_tmtb")
            };

        $.ajax({
          type: "POST",
          url: "/evaluaciones/agregar_psico",
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function () {
            alert("✅ Estudiante agregado correctamente.");
            cerrarModal();
          },
          error: function () {
            alert("❌ Error al agregar estudiante");
          }
        });
      });

      // Editar evaluación
      $('#formEditarPsico').off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);

       const data = {
            id_estudiante: formData.get("id"),
            rut: formData.get("rut"),
            gestion: formData.get("gestion"),
            rut_evaluador: formData.get("rut_evaluador"),
            fecha_evaluacion: formData.get("fecha_evaluacion"),
            rut_proceso: formData.get("rut_proceso"),
            fecha_proceso: formData.get("fecha_proceso"),
            edad_social: formData.get("edad_social"),
            edad_cronol: formData.get("edad_cronol"),
            reev_w: formData.get("reev_w"),
            psd_a: formData.get("psd_a"),
            psd_b: formData.get("psd_b"),
            pscca_a: formData.get("pscca_a"),
            pscca_b: formData.get("pscca_b"),
            psctda_a: formData.get("psctda_a"),
            psctda_b: formData.get("psctda_b"),
            pscoc_a: formData.get("pscoc_a"),
            pscoc_b: formData.get("pscoc_b"),
            cit_punt: formData.get("cit_punt"),
            cit_per: formData.get("cit_per"),
            cit_desc: formData.get("cit_desc"),
            cit_diag: formData.get("cit_diag"),
            cv_punt: formData.get("cv_punt"),
            cv_per: formData.get("cv_per"),
            cv_desc: formData.get("cv_desc"),
            cv_diag: formData.get("cv_diag"),
            ve_punt: formData.get("ve_punt"),
            ve_per: formData.get("ve_per"),
            ve_desc: formData.get("ve_desc"),
            ve_diag: formData.get("ve_diag"),
            rf_punt: formData.get("rf_punt"),
            rf_per: formData.get("rf_per"),
            rf_desc: formData.get("rf_desc"),
            rf_diag: formData.get("rf_diag"),
            mt_punt: formData.get("mt_punt"),
            mt_per: formData.get("mt_per"),
            mt_desc: formData.get("mt_desc"),
            mt_diag: formData.get("mt_diag"),
            vp_punt: formData.get("vp_punt"),
            vp_per: formData.get("vp_per"),
            vp_desc: formData.get("vp_desc"),
            vp_diag: formData.get("vp_diag"),
            ca_punt: formData.get("ca_punt"),
            ca_per: formData.get("ca_per"),
            ca_desc: formData.get("ca_desc"),
            ca_diag: formData.get("ca_diag"),
            cat: formData.get("cat"),
            rp_punt: formData.get("rp_punt"),
            rp_per: formData.get("rp_per"),
            rp_desc: formData.get("rp_desc"),
            rp_diag: formData.get("rp_diag"),
            cc_punt: formData.get("cc_punt"),
            cc_per: formData.get("cc_per"),
            cc_desc: formData.get("cc_desc"),
            cc_diag: formData.get("cc_diag"),
            an_punt: formData.get("an_punt"),
            an_per: formData.get("an_per"),
            an_desc: formData.get("an_desc"),
            an_diag: formData.get("an_diag"),
            mr_punt: formData.get("mr_punt"),
            mr_per: formData.get("mr_per"),
            mr_desc: formData.get("mr_desc"),
            mr_diag: formData.get("mr_diag"),
            rd_punt: formData.get("rd_punt"),
            rd_per: formData.get("rd_per"),
            rd_desc: formData.get("rd_desc"),
            rd_diag: formData.get("rd_diag"),
            cl_punt: formData.get("cl_punt"),
            cl_per: formData.get("cl_per"),
            cl_desc: formData.get("cl_desc"),
            cl_diag: formData.get("cl_diag"),
            voc_punt: formData.get("voc_punt"),
            voc_per: formData.get("voc_per"),
            voc_desc: formData.get("voc_desc"),
            voc_diag: formData.get("voc_diag"),
            bal_punt: formData.get("bal_punt"),
            bal_per: formData.get("bal_per"),
            bal_desc: formData.get("bal_desc"),
            bal_diag: formData.get("bal_diag"),
            rv_punt: formData.get("rv_punt"),
            rv_per: formData.get("rv_per"),
            rv_desc: formData.get("rv_desc"),
            rv_diag: formData.get("rv_diag"),
            ri_punt: formData.get("ri_punt"),
            ri_per: formData.get("ri_per"),
            ri_desc: formData.get("ri_desc"),
            ri_diag: formData.get("ri_diag"),
            bs_punt: formData.get("bs_punt"),
            bs_per: formData.get("bs_per"),
            bs_desc: formData.get("bs_desc"),
            bs_diag: formData.get("bs_diag"),
            ari_punt: formData.get("ari_punt"),
            ari_per: formData.get("ari_per"),
            ari_desc: formData.get("ari_desc"),
            ari_diag: formData.get("ari_diag"),
            inf_punt: formData.get("inf_punt"),
            inf_per: formData.get("inf_per"),
            inf_desc: formData.get("inf_desc"),
            inf_diag: formData.get("inf_diag"),
            hab_con: formData.get("hab_con"),
            hab_soc: formData.get("hab_soc"),
            hab_pra: formData.get("hab_pra"),
            icapmot_punt: formData.get("icapmot_punt"),
            icapmot_desc: formData.get("icapmot_desc"),
            icapsoc_punt: formData.get("icapsoc_punt"),
            icapsoc_desc: formData.get("icapsoc_desc"),
            icapper_punt: formData.get("icapper_punt"),
            icapper_desc: formData.get("icapper_desc"),
            icapdia_punt: formData.get("icapdia_punt"),
            icapdia_desc: formData.get("icapdia_desc"),
            psicotda: formData.get("psicotda"),
            evtda: formData.get("evtda"),
            tr_punt: formData.get("tr_punt"),
            tr_comp: formData.get("tr_comp"),
            ta_punt: formData.get("ta_punt"),
            ta_comp: formData.get("ta_comp"),
            o_punt: formData.get("o_punt"),
            o_desc: formData.get("o_desc"),
            o_comp: formData.get("o_comp"),
            c_desc: formData.get("c_desc"),
            c_punt: formData.get("c_punt"),
            c_comp: formData.get("c_comp"),
            tot_punt: formData.get("tot_punt"),
            tot_desc: formData.get("tot_desc"),
            tot_comp: formData.get("tot_comp"),
            con_desc: formData.get("con_desc"),
            con_punt: formData.get("con_punt"),
            con_comp: formData.get("con_comp"),
            var_comp: formData.get("var_comp"),
            var_desc: formData.get("var_desc"),
            var_punt: formData.get("var_punt"),
            tmta_desc: formData.get("tmta_desc"),
            tmta_time: formData.get("tmta_time"),
            tmtb_desc: formData.get("tmtb_desc"),
            tmtb_time: formData.get("tmtb_time"),
            obser_psi: formData.get("obser_psi"),
            tda: formData.get("tda"),
            tipologia:formData.get("tipologia"),
            fortalezas: formData.get("fortalezas"),
            debilidades: formData.get("debilidades"),
            fun_pie: formData.get("fun_pie"),
            sugerencia: formData.get("sugerencia"),
            evapaicog: formData.get("evapaicog"),
            puntaje: formData.get("puntaje"),
            evapaicog_b: formData.get("evapaicog_b"),
            puntaje_b: formData.get("puntaje_b"),               
            estado_psico: formData.get("estado_psico"),
            errores_tmta: formData.get("errores_tmta"),
            errores_tmtb: formData.get("errores_tmtb")
        };

        $.ajax({
          type: "POST",
          url: "/evaluaciones/editar_psico",
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            if (response.actualizado) {
              alert("✅ Valoración actualizada correctamente.");
            } else {
              alert("⚠️ No se realizaron cambios.");
            }
            cerrarModal();
          },
          error: function () {
            alert("❌ Error al actualizar estudiante");
          }
        });
      });
    });
  }

  function cerrarModal() {
    document.activeElement.blur();
    $("#modalEstudiante").modal("hide");
    $("#modalEstudiante").on("hidden.bs.modal", function () {
      $("#modalEstudianteBody").empty();
      $("#modalEstudianteLabel").text("");
      $(this).off("hidden.bs.modal");
    });
  }

  $(document).on("click", ".btn-agregar-estudiante", function () {
    const id = $(this).data("id");

    cargarModalevaluaciones("/evaluaciones/agregarlo_psico/" + id, "Agregar evaluaciones");
    $("#modalevaluaciones").modal("hide").on("hidden.bs.modal", function () {
      $("#modalevaluacionesBody").empty();
    });
    $("#modalevaluaciones").hide();
  });

  $(document).on("click", ".btn-ver-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/ver_psicologico/" + id, "Ver evaluaciones");
  });

  $(document).on("click", ".btn-editar-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/editarlo_psico/" + id, "Editar evaluaciones");
  });

  $(document).on("click", ".btn-eliminar-estudiante", function () {
    const id = $(this).data("id");
    if (confirm("¿Estás seguro de eliminar esta evaluación?")) {
      $.post("/evaluacioness/eliminar/" + id, function () {
        alert("🗑️ Evaluación eliminada.");
        $("#form_listantecedentes").submit();
      });
    }
  });
});
