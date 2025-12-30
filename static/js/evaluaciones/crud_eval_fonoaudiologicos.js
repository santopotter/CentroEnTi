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
      url: "/listado_eval_fono",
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
          const claseFila = obtenerClaseEstado(item.estado_fono); // color seg�n estado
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
        $("#idestablecimiento").empty(); // vaciamos el select

        // ?? solo mostrar el establecimiento del usuario
        if (userEstablecimientoId && parseInt(userEstablecimientoId) > 0) {
          const item = lista.find(e => e.id_establecimiento == userEstablecimientoId);
          if (item) {
            $("#idestablecimiento").append(
              `<option value="${item.id_establecimiento}">${item.nombre}</option>`
            );
          }
        } else {
          // si es admin u otro rol que puede elegir, mostramos todos
          $("#idestablecimiento").append(`<option value="">-- Seleccione una opción --</option>`);
          lista.forEach(item => {
            $("#idestablecimiento").append(
              `<option value="${item.id_establecimiento}">${item.nombre}</option>`
            );
          });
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
      $("#formAgregarfono").off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);

        const data = {
        id_estudiante: formData.get("id"),
        rut: formData.get("rut"),
        rut_evaluador : formData.get("rut_evaluador"),
        gestion : formData.get("gestion"),
        fecha_proceso : formData.get("fecha_proceso"),
        semestre : formData.get("semestre"),
        fecha_diagnostico : formData.get("fecha_diagnostico"),
        tipoevaluacion : formData.get("tipoevaluacion"),
        par_reev : formData.get("par_reev"),
        par_teprosif : formData.get("par_teprosif"),
        par_tecal : formData.get("par_tecal"),
        par_stsgr : formData.get("par_stsgr"),
        par_stsge : formData.get("par_stsge"),
        par_idtel : formData.get("par_idtel"),
        teprosif_infde : formData.get("teprosif_infde"),
        teprosif_infpun : formData.get("teprosif_infpun"),
        teprosif_infren : formData.get("teprosif_infren"),
        tecal_global_infde : formData.get("tecal_global_infde"),
        tecal_global_infpunt : formData.get("tecal_global_infpunt"),
        tecal_global_infren : formData.get("tecal_global_infren"),
        tecal_voc_infde : formData.get("tecal_voc_infde"),
        tecal_voc_infpunt : formData.get("tecal_voc_infpunt"),
        tecal_voc_infren : formData.get("tecal_voc_infren"),
        tecal_morf_infde : formData.get("tecal_morf_infde"),
        tecal_morf_infpunt : formData.get("tecal_morf_infpunt"),
        tecal_morf_infren : formData.get("tecal_morf_infren"),
        tecal_sint_infde : formData.get("tecal_sint_infde"),
        tecal_sint_infpunt : formData.get("tecal_sint_infpunt"),
        tecal_sint_infren : formData.get("tecal_sint_infren"),
        stsgr_infde : formData.get("stsgr_infde"),
        stsgr_infpunt : formData.get("stsgr_infpunt"),
        stsgr_infper : formData.get("stsgr_infper"),
        stsgr_infren : formData.get("stsgr_infren"),
        stsge_infde : formData.get("stsge_infde"),
        stsge_infpunt : formData.get("stsge_infpunt"),
        stsge_infper : formData.get("stsge_infper"),
        stsge_infren : formData.get("stsge_infren"),
        idtel1f_infpunt : formData.get("idtel1f_infpunt"),
        idtel1f_infcor : formData.get("idtel1f_infcor"),
        idtel1m_infpunt : formData.get("idtel1m_infpunt"),
        idtel1m_infcor : formData.get("idtel1m_infcor"),
        idtel1s_infpunt : formData.get("idtel1s_infpunt"),
        idtel1s_infcor : formData.get("idtel1s_infcor"),
        idtel1p_infpunt : formData.get("idtel1p_infpunt"),
        idtel1p_infcor : formData.get("idtel1p_infcor"),
        idtel1t_infpunt : formData.get("idtel1t_infpunt"),
        idtel1t_infcor : formData.get("idtel1t_infcor"),
        idtel1rp_infpunt : formData.get("idtel1rp_infpunt"),
        idtel1rp_infcor : formData.get("idtel1rp_infcor"),
        idtel1sp_infpunt : formData.get("idtel1sp_infpunt"),
        idtel1sp_infcor : formData.get("idtel1sp_infcor"),
        idtel1sa_infpunt : formData.get("idtel1sa_infpunt"),
        idtel1sa_infcor : formData.get("idtel1sa_infcor"),
        idtel1rf_infpunt : formData.get("idtel1rf_infpunt"),
        idtel1rf_infcor : formData.get("idtel1rf_infcor"),
        idtel1rm_infpunt : formData.get("idtel1rm_infpunt"),
        idtel1rm_infcor : formData.get("idtel1rm_infcor"),
        idtel1rc_infpunt : formData.get("idtel1rc_infpunt"),
        idtel1trc_infcor : formData.get("idtel1trc_infcor"),
        idtel1fh_infpunt : formData.get("idtel1fh_infpunt"),
        idtel1fh_infcor : formData.get("idtel1fh_infcor"),
        idtel1tot_infpunt : formData.get("idtel1tot_infpunt"),
        idtel1tot_infcor : formData.get("idtel1tot_infcor"),
        idtel2f_infpunt : formData.get("idtel2f_infpunt"),
        idtel2f_infcor : formData.get("idtel2f_infcor"),
        idtel2m_infpunt : formData.get("idtel2m_infpunt"),
        idtel2m_infcor : formData.get("idtel2m_infcor"),
        idtel2s_infpunt : formData.get("idtel2s_infpunt"),
        idtel2s_infcor : formData.get("idtel2s_infcor"),
        idtel2p_infpunt : formData.get("idtel2p_infpunt"),
        idtel2p_infcor : formData.get("idtel2p_infcor"),
        idtel2t_infpunt : formData.get("idtel2t_infpunt"),
        idtel2t_infcor : formData.get("idtel2t_infcor"),
        idtel2rp_infpunt : formData.get("idtel2rp_infpunt"),
        idtel2rp_infcor : formData.get("idtel2rp_infcor"),
        idtel2sp_infpunt : formData.get("idtel2sp_infpunt"),
        idtel2sp_infcor : formData.get("idtel2sp_infcor"),
        idtel2sa_infpunt : formData.get("idtel2sa_infpunt"),
        idtel2sa_infcor : formData.get("idtel2sa_infcor"),
        idtel2rf_infpunt : formData.get("idtel2rf_infpunt"),
        idtel2rf_infcor : formData.get("idtel2rf_infcor"),
        idtel2rm_infpunt : formData.get("idtel2rm_infpunt"),
        idtel2rm_infcor : formData.get("idtel2rm_infcor"),
        idtel2rc_infpunt : formData.get("idtel2rc_infpunt"),
        idtel2trc_infcor : formData.get("idtel2trc_infcor"),
        idtel2fh_infpunt : formData.get("idtel2fh_infpunt"),
        idtel2fh_infcor : formData.get("idtel2fh_infcor"),
        idtel2tot_infpunt : formData.get("idtel2tot_infpunt"),
        idtel2tot_infcor : formData.get("idtel2tot_infcor"),
        pefes1ec_infpunt : formData.get("pefes1ec_infpunt"),
        pefes1ec_infcor : formData.get("pefes1ec_infcor"),
        pefes1rtu_infpunt : formData.get("pefes1rtu_infpunt"),
        pefes1rtu_infcor : formData.get("pefes1rtu_infcor"),
        pefes1d_infpunt : formData.get("pefes1d_infpunt"),
        pefes1d_infcor : formData.get("pefes1d_infcor"),
        pefes1sv_infpunt : formData.get("pefes1sv_infpunt"),
        pefes1sv_infcor : formData.get("pefes1sv_infcor"),
        pefes1aa_infpunt : formData.get("pefes1aa_infpunt"),
        pefes1aa_infcor : formData.get("pefes1aa_infcor"),
        pefes1sa_infpunt : formData.get("pefes1sa_infpunt"),
        pefes1sa_infcor : formData.get("pefes1sa_infcor"),
        pefes1clf_infpunt : formData.get("pefes1clf_infpunt"),
        pefes1clf_infcor : formData.get("pefes1clf_infcor"),
        pefes1tota_infpunt : formData.get("pefes1tota_infpunt"),
        pefes1tota_infcor : formData.get("pefes1tota_infcor"),
        pefem1co_infpunt : formData.get("pefem1co_infpunt"),
        pefem1co_infcor : formData.get("pefem1co_infcor"),
        pefem1com_infpunt : formData.get("pefem1com_infpunt"),
        pefem1com_infcor : formData.get("pefem1com_infcor"),
        pefem1n_infpunt : formData.get("pefem1n_infpunt"),
        pefem1n_infcor : formData.get("pefem1n_infcor"),
        pefem1desc_infpunt : formData.get("pefem1desc_infpunt"),
        pefem1desc_infcor : formData.get("pefem1desc_infcor"),
        pefem1arg_infpunt : formData.get("pefem1arg_infpunt"),
        pefem1arg_infcor : formData.get("pefem1arg_infcor"),
        pefem1totb_infpunt : formData.get("pefem1totb_infpunt"),
        pefem1totb_infcor : formData.get("pefem1totb_infcor"),
        pefe1totab_infpunt : formData.get("pefe1totab_infpunt"),
        pefe1totab_infcor : formData.get("pefe1totab_infcor"),
        pefe1ren_infpunt : formData.get("pefe1ren_infpunt"),
        pefes2mv_infpunt : formData.get("pefes2mv_infpunt"),
        pefes2mv_infcor : formData.get("pefes2mv_infcor"),
        pefes2sa_infpunt : formData.get("pefes2sa_infpunt"),
        pefes2sa_infcor : formData.get("pefes2sa_infcor"),
        pefes2ec_infpunt : formData.get("pefes2ec_infpunt"),
        pefes2ec_infcor : formData.get("pefes2ec_infcor"),
        pefes2lf_infpunt : formData.get("pefes2lf_infpunt"),
        pefes2lf_infcor : formData.get("pefes2lf_infcor"),
        pefes2tota_infpunt : formData.get("pefes2tota_infpunt"),
        pefes2tota_infcor : formData.get("pefes2tota_infcor"),
        pefem2co_infpunt : formData.get("pefem2co_infpunt"),
        pefem2co_infcor : formData.get("pefem2co_infcor"),
        pefem2ucs_infpunt : formData.get("pefem2ucs_infpunt"),
        pefem2ucs_infcor : formData.get("pefem2ucs_infcor"),
        pefem2md_infpunt : formData.get("pefem2md_infpunt"),
        pefem2md_infcor : formData.get("pefem2md_infcor"),
        pefem2com_infpunt : formData.get("pefem2com_infpunt"),
        pefem2com_infcor : formData.get("pefem2com_infcor"),
        pefem2totb_infpunt : formData.get("pefem2totb_infpunt"),
        pefem2totb_infcor : formData.get("pefem2totb_infcor"),
        pefep2sit_infpunt : formData.get("pefep2sit_infpunt"),
        pefep2sit_infcor : formData.get("pefep2sit_infcor"),
        pefep2totc_infpunt : formData.get("pefep2totc_infpunt"),
        pefep2totc_infcor : formData.get("pefep2totc_infcor"),
        pefe2totabc_infpunt : formData.get("pefe2totabc_infpunt"),
        pefe2totabc_infcor : formData.get("pefe2totabc_infcor"),
        pefe2ren_infpunt : formData.get("pefe2ren_infpunt"),
        predis_infpunt : formData.get("predis_infpunt"),
        predis_infcor : formData.get("predis_infcor"),
        predicl1_infpunt : formData.get("predicl1_infpunt"),
        predicl1_infcor : formData.get("predicl1_infcor"),
        predia_infpunt : formData.get("predia_infpunt"),
        predia_infcor : formData.get("predia_infcor"),
        predicl2_infpunt : formData.get("predicl2_infpunt"),
        predicl2_infcor : formData.get("predicl2_infcor"),
        prediinf_infpunt : formData.get("prediinf_infpunt"),
        prediinf_infcor : formData.get("prediinf_infcor"),
        preditota_infpunt : formData.get("preditota_infpunt"),
        preditota_infcor : formData.get("preditota_infcor"),
        prediptot_infpunt : formData.get("prediptot_infpunt"),
        prediptot_infcor : formData.get("prediptot_infcor"),
        predide_infpunt : formData.get("predide_infpunt"),
        predide_infcor : formData.get("predide_infcor"),
        predin_infpunt : formData.get("predin_infpunt"),
        predin_infcor : formData.get("predin_infcor"),
        preditotf_infpunt : formData.get("preditotf_infpunt"),
        preditotf_infcor : formData.get("preditotf_infcor"),
        predisitotc_infpunt : formData.get("predisitotc_infpunt"),
        predisitotc_infcor : formData.get("predisitotc_infcor"),
        predifpp : formData.get("predifpp"),
        predife : formData.get("predife"),
        predifom : formData.get("predifom"),
        predifpm : formData.get("predifpm"),
        predifm : formData.get("predifm"),
        predifapp : formData.get("predifapp"),
        predifcs : formData.get("predifcs"),
        predinprep : formData.get("predinprep"),
        predinnacc : formData.get("predinnacc"),
        predinnobs : formData.get("predinnobs"),
        predinres : formData.get("predinres"),
        predinepc : formData.get("predinepc"),
        predinfin : formData.get("predinfin"),
        predincoms : formData.get("predincoms"),
        predicte : formData.get("predicte"),
        predicre : formData.get("predicre"),
        predicrc : formData.get("predicrc"),
        predictm : formData.get("predictm"),
        predictd : formData.get("predictd"),
        predictem : formData.get("predictem"),
        predicrelt : formData.get("predicrelt"),
        predicrelc : formData.get("predicrelc"),
        predictipm : formData.get("predictipm"),
        predicntotn : formData.get("predicntotn"),
        habla : formData.get("habla"),
        nivel_fonetico : formData.get("nivel_fonetico"),
        nivel_semantico : formData.get("nivel_semantico"),
        nivel_morfosin : formData.get("nivel_morfosin"),
        nivel_pragmatico : formData.get("nivel_pragmatico"),
        sugerencias : formData.get("sugerencias"),
        fortalezas : formData.get("fortalezas"),
        debilidades : formData.get("debilidades"),
        par_eva_pai_comunicacional : formData.get("par_eva_pai_comunicacional"),
        puntaje : formData.get("puntaje"),
        par_eva_pai_comunicacional_b : formData.get("par_eva_pai_comunicacional_b"),
        puntaje_b : formData.get("puntaje_b"),        
        estado_fono : formData.get("estado_fono"),
        stsge_de : formData.get("stsge_de"),
        stsge_punt : formData.get("stsge_punt"),
        stsge_per : formData.get("stsge_per"),
        stsge_ren : formData.get("stsge_ren"),
        idtel2p_invsil : formData.get("idtel2p_invsil"),
        idtel2c_invsil : formData.get("idtel2c_invsil"),
        idtel2p_unfon : formData.get("idtel2p_unfon"),
        idtel2c_unfon : formData.get("idtel2c_unfon"),
        intel2p_relat : formData.get("intel2p_relat"),
        intel2c_relat : formData.get("intel2c_relat"),
        intel2p_formcon : formData.get("intel2p_formcon"),
        intel2c_formcon : formData.get("intel2c_formcon"),
        intel2c_recon : formData.get("intel2c_recon"),
        intel2p_resin : formData.get("intel2p_resin"),
        pefe1sp_evcat : formData.get("pefe1sp_evcat"),
        pefe1sc_evcat : formData.get("pefe1sc_evcat"),
        pefe1sp_def : formData.get("pefe1sp_def"),
        pefe1sc_def : formData.get("pefe1sc_def"),
        pefe1sp_aud : formData.get("pefe1sp_aud"),
        pefe1sc_aud : formData.get("pefe1sc_aud"),
        pefe1sp_cont : formData.get("pefe1sp_cont"),
        pefe1sc_cont : formData.get("pefe1sc_cont"),
        pefe1sp_tota : formData.get("pefe1sp_tota"),
        pefe1sc_tota : formData.get("pefe1sc_tota"),
        pefe1mp_orext : formData.get("pefe1mp_orext"),
        pefe1mc_orext : formData.get("pefe1mc_orext"),
        pefe1mp_compor : formData.get("pefe1mp_compor"),
        pefe1mc_compor : formData.get("pefe1mc_compor"),
        pefe1mp_narr : formData.get("pefe1mp_narr"),
        pefe1mc_narr : formData.get("pefe1mc_narr"),
        pefe1mp_desc : formData.get("pefe1mp_desc"),
        pefe1mc_desc : formData.get("pefe1mc_desc"),
        pefe1mp_lenges : formData.get("pefe1mp_lenges"),
        pefe1mc_lenges : formData.get("pefe1mc_lenges"),
        pefe1mp_totb : formData.get("pefe1mp_totb"),
        pefe1mc_totb : formData.get("pefe1mc_totb"),
        pefe1cp_corel : formData.get("pefe1cp_corel"),
        pefe1cc_corel : formData.get("pefe1cc_corel"),
        pefe1cp_resit : formData.get("pefe1cp_resit"),
        pefe1cc_resit : formData.get("pefe1cc_resit"),
        pefe1cp_recab : formData.get("pefe1cp_recab"),
        pefe1cc_recab : formData.get("pefe1cc_recab"),
        pefe1cp_ejor : formData.get("pefe1cp_ejor"),
        pefe1cc_ejor : formData.get("pefe1cc_ejor"),
        pefe1cp_totc : formData.get("pefe1cp_totc"),
        pefe1cc_totc : formData.get("pefe1cc_totc"),
        pefe1cp_totabc : formData.get("pefe1cp_totabc"),
        pefe1c_totcort : formData.get("pefe1c_totcort"),
        pefe1_rend : formData.get("pefe1_rend"),
        kelee1_conim : formData.get("kelee1_conim"),
        kelee1_discau : formData.get("kelee1_discau"),
        kelee1_idfon : formData.get("kelee1_idfon"),
        kelee1_velden : formData.get("kelee1_velden"),
        kelee1_consil : formData.get("kelee1_consil"),
        kelee1_confon : formData.get("kelee1_confon"),
        kelee1_voc : formData.get("kelee1_voc"),
        kelee1_disc : formData.get("kelee1_disc"),
        kelee1_leclog : formData.get("kelee1_leclog"),
        kelee1_inf : formData.get("kelee1_inf"),
        kelee1_prialf : formData.get("kelee1_prialf"),
        kelee2_conlex : formData.get("kelee2_conlex"),
        kelee2_confono : formData.get("kelee2_confono"),
        kelee2_prialf : formData.get("kelee2_prialf"),
        kelee2_deco : formData.get("kelee2_deco"),
        kelee2_recvi : formData.get("kelee2_recvi"),
        kelee2_conim : formData.get("kelee2_conim"),
        kelee2_flulec : formData.get("kelee2_flulec"),
        kelee2_vocab : formData.get("kelee2_vocab"),
        kelee2_conmor : formData.get("kelee2_conmor"),
        kelee2_contex : formData.get("kelee2_contex"),
        kelee2_razver : formData.get("kelee2_razver"),
        kelee2_sint : formData.get("kelee2_sint"),
        kelee2_teomen : formData.get("kelee2_teomen"),
        kelee2_motim : formData.get("kelee2_motim"),
        kelee2_funej : formData.get("kelee2_funej"),
        kelee2_habtra : formData.get("kelee2_habtra"),
        kelee2_gentex : formData.get("kelee2_gentex"),
        kelee2_etlec : formData.get("kelee2_etlec"),
        kelee2_calec : formData.get("kelee2_calec"),
        dsmiv_dsmv : formData.get("dsmiv_dsmv"),
        fono_aula : formData.get("fono_aula"),
        apoyo_comunicacional : formData.get("apoyo_comunicacional"),
        avances_fonetico_fonologico : formData.get("avances_fonetico_fonologico"),
        avances_semantico : formData.get("avances_semantico"),
        avances_morfosintaxis : formData.get("avances_morfosintaxis"),
        avances_pragmatica : formData.get("avances_pragmatica"),
        equipo_transdisciplinario : formData.get("equipo_transdisciplinario")

        };

        $.ajax({
          type: "POST",
          url: "/evaluaciones/agregar_fono",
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
      $('#formEditarFonoaudio').off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);

        const data = {
        id_estudiante: formData.get("id"),
        rut_evaluador: formData.get("rut_evaluador"),
        rut_evaluador : formData.get("rut_evaluador"),
        gestion : formData.get("gestion"),
        fecha_proceso : formData.get("fecha_proceso"),
        semestre : formData.get("semestre"),
        fecha_diagnostico : formData.get("fecha_diagnostico"),
        tipoevaluacion : formData.get("tipoevaluacion"),
        par_reev : formData.get("par_reev"),
        par_teprosif : formData.get("par_teprosif"),
        par_tecal : formData.get("par_tecal"),
        par_stsgr : formData.get("par_stsgr"),
        par_stsge : formData.get("par_stsge"),
        par_idtel : formData.get("par_idtel"),
        teprosif_infde : formData.get("teprosif_infde"),
        teprosif_infpun : formData.get("teprosif_infpun"),
        teprosif_infren : formData.get("teprosif_infren"),
        tecal_global_infde : formData.get("tecal_global_infde"),
        tecal_global_infpunt : formData.get("tecal_global_infpunt"),
        tecal_global_infren : formData.get("tecal_global_infren"),
        tecal_voc_infde : formData.get("tecal_voc_infde"),
        tecal_voc_infpunt : formData.get("tecal_voc_infpunt"),
        tecal_voc_infren : formData.get("tecal_voc_infren"),
        tecal_morf_infde : formData.get("tecal_morf_infde"),
        tecal_morf_infpunt : formData.get("tecal_morf_infpunt"),
        tecal_morf_infren : formData.get("tecal_morf_infren"),
        tecal_sint_infde : formData.get("tecal_sint_infde"),
        tecal_sint_infpunt : formData.get("tecal_sint_infpunt"),
        tecal_sint_infren : formData.get("tecal_sint_infren"),
        stsgr_infde : formData.get("stsgr_infde"),
        stsgr_infpunt : formData.get("stsgr_infpunt"),
        stsgr_infper : formData.get("stsgr_infper"),
        stsgr_infren : formData.get("stsgr_infren"),
        stsge_infde : formData.get("stsge_infde"),
        stsge_infpunt : formData.get("stsge_infpunt"),
        stsge_infper : formData.get("stsge_infper"),
        stsge_infren : formData.get("stsge_infren"),
        idtel1f_infpunt : formData.get("idtel1f_infpunt"),
        idtel1f_infcor : formData.get("idtel1f_infcor"),
        idtel1m_infpunt : formData.get("idtel1m_infpunt"),
        idtel1m_infcor : formData.get("idtel1m_infcor"),
        idtel1s_infpunt : formData.get("idtel1s_infpunt"),
        idtel1s_infcor : formData.get("idtel1s_infcor"),
        idtel1p_infpunt : formData.get("idtel1p_infpunt"),
        idtel1p_infcor : formData.get("idtel1p_infcor"),
        idtel1t_infpunt : formData.get("idtel1t_infpunt"),
        idtel1t_infcor : formData.get("idtel1t_infcor"),
        idtel1rp_infpunt : formData.get("idtel1rp_infpunt"),
        idtel1rp_infcor : formData.get("idtel1rp_infcor"),
        idtel1sp_infpunt : formData.get("idtel1sp_infpunt"),
        idtel1sp_infcor : formData.get("idtel1sp_infcor"),
        idtel1sa_infpunt : formData.get("idtel1sa_infpunt"),
        idtel1sa_infcor : formData.get("idtel1sa_infcor"),
        idtel1rf_infpunt : formData.get("idtel1rf_infpunt"),
        idtel1rf_infcor : formData.get("idtel1rf_infcor"),
        idtel1rm_infpunt : formData.get("idtel1rm_infpunt"),
        idtel1rm_infcor : formData.get("idtel1rm_infcor"),
        idtel1rc_infpunt : formData.get("idtel1rc_infpunt"),
        idtel1trc_infcor : formData.get("idtel1trc_infcor"),
        idtel1fh_infpunt : formData.get("idtel1fh_infpunt"),
        idtel1fh_infcor : formData.get("idtel1fh_infcor"),
        idtel1tot_infpunt : formData.get("idtel1tot_infpunt"),
        idtel1tot_infcor : formData.get("idtel1tot_infcor"),
        idtel2f_infpunt : formData.get("idtel2f_infpunt"),
        idtel2f_infcor : formData.get("idtel2f_infcor"),
        idtel2m_infpunt : formData.get("idtel2m_infpunt"),
        idtel2m_infcor : formData.get("idtel2m_infcor"),
        idtel2s_infpunt : formData.get("idtel2s_infpunt"),
        idtel2s_infcor : formData.get("idtel2s_infcor"),
        idtel2p_infpunt : formData.get("idtel2p_infpunt"),
        idtel2p_infcor : formData.get("idtel2p_infcor"),
        idtel2t_infpunt : formData.get("idtel2t_infpunt"),
        idtel2t_infcor : formData.get("idtel2t_infcor"),
        idtel2rp_infpunt : formData.get("idtel2rp_infpunt"),
        idtel2rp_infcor : formData.get("idtel2rp_infcor"),
        idtel2sp_infpunt : formData.get("idtel2sp_infpunt"),
        idtel2sp_infcor : formData.get("idtel2sp_infcor"),
        idtel2sa_infpunt : formData.get("idtel2sa_infpunt"),
        idtel2sa_infcor : formData.get("idtel2sa_infcor"),
        idtel2rf_infpunt : formData.get("idtel2rf_infpunt"),
        idtel2rf_infcor : formData.get("idtel2rf_infcor"),
        idtel2rm_infpunt : formData.get("idtel2rm_infpunt"),
        idtel2rm_infcor : formData.get("idtel2rm_infcor"),
        idtel2rc_infpunt : formData.get("idtel2rc_infpunt"),
        idtel2trc_infcor : formData.get("idtel2trc_infcor"),
        idtel2fh_infpunt : formData.get("idtel2fh_infpunt"),
        idtel2fh_infcor : formData.get("idtel2fh_infcor"),
        idtel2tot_infpunt : formData.get("idtel2tot_infpunt"),
        idtel2tot_infcor : formData.get("idtel2tot_infcor"),
        pefes1ec_infpunt : formData.get("pefes1ec_infpunt"),
        pefes1ec_infcor : formData.get("pefes1ec_infcor"),
        pefes1rtu_infpunt : formData.get("pefes1rtu_infpunt"),
        pefes1rtu_infcor : formData.get("pefes1rtu_infcor"),
        pefes1d_infpunt : formData.get("pefes1d_infpunt"),
        pefes1d_infcor : formData.get("pefes1d_infcor"),
        pefes1sv_infpunt : formData.get("pefes1sv_infpunt"),
        pefes1sv_infcor : formData.get("pefes1sv_infcor"),
        pefes1aa_infpunt : formData.get("pefes1aa_infpunt"),
        pefes1aa_infcor : formData.get("pefes1aa_infcor"),
        pefes1sa_infpunt : formData.get("pefes1sa_infpunt"),
        pefes1sa_infcor : formData.get("pefes1sa_infcor"),
        pefes1clf_infpunt : formData.get("pefes1clf_infpunt"),
        pefes1clf_infcor : formData.get("pefes1clf_infcor"),
        pefes1tota_infpunt : formData.get("pefes1tota_infpunt"),
        pefes1tota_infcor : formData.get("pefes1tota_infcor"),
        pefem1co_infpunt : formData.get("pefem1co_infpunt"),
        pefem1co_infcor : formData.get("pefem1co_infcor"),
        pefem1com_infpunt : formData.get("pefem1com_infpunt"),
        pefem1com_infcor : formData.get("pefem1com_infcor"),
        pefem1n_infpunt : formData.get("pefem1n_infpunt"),
        pefem1n_infcor : formData.get("pefem1n_infcor"),
        pefem1desc_infpunt : formData.get("pefem1desc_infpunt"),
        pefem1desc_infcor : formData.get("pefem1desc_infcor"),
        pefem1arg_infpunt : formData.get("pefem1arg_infpunt"),
        pefem1arg_infcor : formData.get("pefem1arg_infcor"),
        pefem1totb_infpunt : formData.get("pefem1totb_infpunt"),
        pefem1totb_infcor : formData.get("pefem1totb_infcor"),
        pefe1totab_infpunt : formData.get("pefe1totab_infpunt"),
        pefe1totab_infcor : formData.get("pefe1totab_infcor"),
        pefe1ren_infpunt : formData.get("pefe1ren_infpunt"),
        pefes2mv_infpunt : formData.get("pefes2mv_infpunt"),
        pefes2mv_infcor : formData.get("pefes2mv_infcor"),
        pefes2sa_infpunt : formData.get("pefes2sa_infpunt"),
        pefes2sa_infcor : formData.get("pefes2sa_infcor"),
        pefes2ec_infpunt : formData.get("pefes2ec_infpunt"),
        pefes2ec_infcor : formData.get("pefes2ec_infcor"),
        pefes2lf_infpunt : formData.get("pefes2lf_infpunt"),
        pefes2lf_infcor : formData.get("pefes2lf_infcor"),
        pefes2tota_infpunt : formData.get("pefes2tota_infpunt"),
        pefes2tota_infcor : formData.get("pefes2tota_infcor"),
        pefem2co_infpunt : formData.get("pefem2co_infpunt"),
        pefem2co_infcor : formData.get("pefem2co_infcor"),
        pefem2ucs_infpunt : formData.get("pefem2ucs_infpunt"),
        pefem2ucs_infcor : formData.get("pefem2ucs_infcor"),
        pefem2md_infpunt : formData.get("pefem2md_infpunt"),
        pefem2md_infcor : formData.get("pefem2md_infcor"),
        pefem2com_infpunt : formData.get("pefem2com_infpunt"),
        pefem2com_infcor : formData.get("pefem2com_infcor"),
        pefem2totb_infpunt : formData.get("pefem2totb_infpunt"),
        pefem2totb_infcor : formData.get("pefem2totb_infcor"),
        pefep2sit_infpunt : formData.get("pefep2sit_infpunt"),
        pefep2sit_infcor : formData.get("pefep2sit_infcor"),
        pefep2totc_infpunt : formData.get("pefep2totc_infpunt"),
        pefep2totc_infcor : formData.get("pefep2totc_infcor"),
        pefe2totabc_infpunt : formData.get("pefe2totabc_infpunt"),
        pefe2totabc_infcor : formData.get("pefe2totabc_infcor"),
        pefe2ren_infpunt : formData.get("pefe2ren_infpunt"),
        predis_infpunt : formData.get("predis_infpunt"),
        predis_infcor : formData.get("predis_infcor"),
        predicl1_infpunt : formData.get("predicl1_infpunt"),
        predicl1_infcor : formData.get("predicl1_infcor"),
        predia_infpunt : formData.get("predia_infpunt"),
        predia_infcor : formData.get("predia_infcor"),
        predicl2_infpunt : formData.get("predicl2_infpunt"),
        predicl2_infcor : formData.get("predicl2_infcor"),
        prediinf_infpunt : formData.get("prediinf_infpunt"),
        prediinf_infcor : formData.get("prediinf_infcor"),
        preditota_infpunt : formData.get("preditota_infpunt"),
        preditota_infcor : formData.get("preditota_infcor"),
        prediptot_infpunt : formData.get("prediptot_infpunt"),
        prediptot_infcor : formData.get("prediptot_infcor"),
        predide_infpunt : formData.get("predide_infpunt"),
        predide_infcor : formData.get("predide_infcor"),
        predin_infpunt : formData.get("predin_infpunt"),
        predin_infcor : formData.get("predin_infcor"),
        preditotf_infpunt : formData.get("preditotf_infpunt"),
        preditotf_infcor : formData.get("preditotf_infcor"),
        predisitotc_infpunt : formData.get("predisitotc_infpunt"),
        predisitotc_infcor : formData.get("predisitotc_infcor"),
        predifpp : formData.get("predifpp"),
        predife : formData.get("predife"),
        predifom : formData.get("predifom"),
        predifpm : formData.get("predifpm"),
        predifm : formData.get("predifm"),
        predifapp : formData.get("predifapp"),
        predifcs : formData.get("predifcs"),
        predinprep : formData.get("predinprep"),
        predinnacc : formData.get("predinnacc"),
        predinnobs : formData.get("predinnobs"),
        predinres : formData.get("predinres"),
        predinepc : formData.get("predinepc"),
        predinfin : formData.get("predinfin"),
        predincoms : formData.get("predincoms"),
        predicte : formData.get("predicte"),
        predicre : formData.get("predicre"),
        predicrc : formData.get("predicrc"),
        predictm : formData.get("predictm"),
        predictd : formData.get("predictd"),
        predictem : formData.get("predictem"),
        predicrelt : formData.get("predicrelt"),
        predicrelc : formData.get("predicrelc"),
        predictipm : formData.get("predictipm"),
        predicntotn : formData.get("predicntotn"),
        habla : formData.get("habla"),
        nivel_fonetico : formData.get("nivel_fonetico"),
        nivel_semantico : formData.get("nivel_semantico"),
        nivel_morfosin : formData.get("nivel_morfosin"),
        nivel_pragmatico : formData.get("nivel_pragmatico"),
        sugerencias : formData.get("sugerencias"),
        fortalezas : formData.get("fortalezas"),
        debilidades : formData.get("debilidades"),
        par_eva_pai_comunicacional : formData.get("par_eva_pai_comunicacional"),
        puntaje : formData.get("puntaje"),
        par_eva_pai_comunicacional_b : formData.get("par_eva_pai_comunicacional_b"),
        puntaje_b : formData.get("puntaje_b"),
        estado_fono : formData.get("estado_fono"),
        stsge_de : formData.get("stsge_de"),
        stsge_punt : formData.get("stsge_punt"),
        stsge_per : formData.get("stsge_per"),
        stsge_ren : formData.get("stsge_ren"),
        idtel2p_invsil : formData.get("idtel2p_invsil"),
        idtel2c_invsil : formData.get("idtel2c_invsil"),
        idtel2p_unfon : formData.get("idtel2p_unfon"),
        idtel2c_unfon : formData.get("idtel2c_unfon"),
        intel2p_relat : formData.get("intel2p_relat"),
        intel2c_relat : formData.get("intel2c_relat"),
        intel2p_formcon : formData.get("intel2p_formcon"),
        intel2c_formcon : formData.get("intel2c_formcon"),
        intel2c_recon : formData.get("intel2c_recon"),
        intel2p_resin : formData.get("intel2p_resin"),
        pefe1sp_evcat : formData.get("pefe1sp_evcat"),
        pefe1sc_evcat : formData.get("pefe1sc_evcat"),
        pefe1sp_def : formData.get("pefe1sp_def"),
        pefe1sc_def : formData.get("pefe1sc_def"),
        pefe1sp_aud : formData.get("pefe1sp_aud"),
        pefe1sc_aud : formData.get("pefe1sc_aud"),
        pefe1sp_cont : formData.get("pefe1sp_cont"),
        pefe1sc_cont : formData.get("pefe1sc_cont"),
        pefe1sp_tota : formData.get("pefe1sp_tota"),
        pefe1sc_tota : formData.get("pefe1sc_tota"),
        pefe1mp_orext : formData.get("pefe1mp_orext"),
        pefe1mc_orext : formData.get("pefe1mc_orext"),
        pefe1mp_compor : formData.get("pefe1mp_compor"),
        pefe1mc_compor : formData.get("pefe1mc_compor"),
        pefe1mp_narr : formData.get("pefe1mp_narr"),
        pefe1mc_narr : formData.get("pefe1mc_narr"),
        pefe1mp_desc : formData.get("pefe1mp_desc"),
        pefe1mc_desc : formData.get("pefe1mc_desc"),
        pefe1mp_lenges : formData.get("pefe1mp_lenges"),
        pefe1mc_lenges : formData.get("pefe1mc_lenges"),
        pefe1mp_totb : formData.get("pefe1mp_totb"),
        pefe1mc_totb : formData.get("pefe1mc_totb"),
        pefe1cp_corel : formData.get("pefe1cp_corel"),
        pefe1cc_corel : formData.get("pefe1cc_corel"),
        pefe1cp_resit : formData.get("pefe1cp_resit"),
        pefe1cc_resit : formData.get("pefe1cc_resit"),
        pefe1cp_recab : formData.get("pefe1cp_recab"),
        pefe1cc_recab : formData.get("pefe1cc_recab"),
        pefe1cp_ejor : formData.get("pefe1cp_ejor"),
        pefe1cc_ejor : formData.get("pefe1cc_ejor"),
        pefe1cp_totc : formData.get("pefe1cp_totc"),
        pefe1cc_totc : formData.get("pefe1cc_totc"),
        pefe1cp_totabc : formData.get("pefe1cp_totabc"),
        pefe1c_totcort : formData.get("pefe1c_totcort"),
        pefe1_rend : formData.get("pefe1_rend"),
        kelee1_conim : formData.get("kelee1_conim"),
        kelee1_discau : formData.get("kelee1_discau"),
        kelee1_idfon : formData.get("kelee1_idfon"),
        kelee1_velden : formData.get("kelee1_velden"),
        kelee1_consil : formData.get("kelee1_consil"),
        kelee1_confon : formData.get("kelee1_confon"),
        kelee1_voc : formData.get("kelee1_voc"),
        kelee1_disc : formData.get("kelee1_disc"),
        kelee1_leclog : formData.get("kelee1_leclog"),
        kelee1_inf : formData.get("kelee1_inf"),
        kelee1_prialf : formData.get("kelee1_prialf"),
        kelee2_conlex : formData.get("kelee2_conlex"),
        kelee2_confono : formData.get("kelee2_confono"),
        kelee2_prialf : formData.get("kelee2_prialf"),
        kelee2_deco : formData.get("kelee2_deco"),
        kelee2_recvi : formData.get("kelee2_recvi"),
        kelee2_conim : formData.get("kelee2_conim"),
        kelee2_flulec : formData.get("kelee2_flulec"),
        kelee2_vocab : formData.get("kelee2_vocab"),
        kelee2_conmor : formData.get("kelee2_conmor"),
        kelee2_contex : formData.get("kelee2_contex"),
        kelee2_razver : formData.get("kelee2_razver"),
        kelee2_sint : formData.get("kelee2_sint"),
        kelee2_teomen : formData.get("kelee2_teomen"),
        kelee2_motim : formData.get("kelee2_motim"),
        kelee2_funej : formData.get("kelee2_funej"),
        kelee2_habtra : formData.get("kelee2_habtra"),
        kelee2_gentex : formData.get("kelee2_gentex"),
        kelee2_etlec : formData.get("kelee2_etlec"),
        kelee2_calec : formData.get("kelee2_calec"),
        dsmiv_dsmv : formData.get("dsmiv_dsmv"),
        fono_aula : formData.get("fono_aula"),
        apoyo_comunicacional : formData.get("apoyo_comunicacional"),
        avances_fonetico_fonologico : formData.get("avances_fonetico_fonologico"),
        avances_semantico : formData.get("avances_semantico"),
        avances_morfosintaxis : formData.get("avances_morfosintaxis"),
        avances_pragmatica : formData.get("avances_pragmatica"),
        equipo_transdisciplinario : formData.get("equipo_transdisciplinario")
        };

        $.ajax({
          type: "POST",
          url: "/evaluaciones/editar_fono",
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
  
    cargarModalevaluaciones("/evaluaciones/agregarlo_fonoaudio/" +id, "Agregar evaluaciones");
    $("#modalevaluaciones").modal("hide").on("hidden.bs.modal", function () {
      $("#modalevaluacionesBody").empty();
    });
    $("#modalevaluaciones").hide();
  });

  $(document).on("click", ".btn-ver-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/ver_fonoaudio/" + id, "Ver evaluaciones");
  });

  $(document).on("click", ".btn-editar-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/editarlo_fonoaudio/" + id, "Editar evaluaciones");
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
