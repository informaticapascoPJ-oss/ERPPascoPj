from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.db import IntegrityError
from django.utils import timezone
from django.http import JsonResponse # <--- ¡IMPORTANTE!

from django.db import connection
from collections import defaultdict
import json # Necesario para serializar a JSON
import datetime # Para manejar fechas

from .models import Oficina, t_Usuario, t_Visita # Importar todos los modelos necesarios
from .forms import UsuarioForm # Importar el formulario de usuario

# ###########################################################################
#       Trabajo con la conecxion de la base de datos
# ###########################################################################


import pyodbc

# Configuración de conexión
connection_string = (
    "Driver=SQL Anywhere 11;"
    "ENG=srv11_Testing;"
    "DBN=sij11_001_29_01;"
    "UID=dba;"
    "PWD=sql;"
    "LINKS=tcpip(host=172.17.160.62;port=7000);"
)

# ------ Paginas de Inicio ------
def index(request):
    return render(request, 'main/index.html', {'mensaje': 'Hola Django desde plantilla'})
# ------- Fin Inicio -------

# ------ Paginas de Reportes ------
def produccion(request):
    sedes = []
    try:
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        
        # Traemos solo las columnas que queremos
        cursor.execute("SELECT c_sede, c_sede_prin, x_desc_sede, x_direccion FROM sede")
        rows = cursor.fetchall()
        
        for row in rows:
            sedes.append({
                'c_sede': row[0],
                'c_sede_prin': row[1],
                'x_desc_sede': row[2],
                'x_direccion': row[3],
            })
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print("❌ Error al consultar 'sede':", e)
    
    return render(request, 'main/Reportes/produccion.html', {'sedes': sedes})






def audiencias(request):
    data_audiencias = []
    
    # Consulta SQL LIMPIA (Asegúrate de copiar esto tal cual para eliminar el '\xa0')
    sql_query = """
    SELECT
        DISTRITO_JUDICIAL,
        SEDE,
        NOMBRE_DEPENDENCIA_SIJ,
        TIPO_ORGANO,
        ESPECIALIDAD,
        SUB_ESPECIALIDAD,
        NRO_EXPEDIENTE,
        AUDIENCIA,
        TIPO_AUDIENCIA,
        INICIO_AUDIENCIA,
        TERMINO_AUDIENCIA,
        PROGRAMADA_ESTADO,
        REALIZADA_ESTADO
    FROM (
        SELECT
            DNS_ID=(SELECT convert(INT,cfg_codpar) FROM dba.ipt_cfg Noholdlock),
            FECHA_MARATON=CONVERT(DATE,a.f_inicio),
            IDDJSIJ=(SELECT cfg_c_distrito FROM dba.ipt_cfg Noholdlock),
            DISTRITO_JUDICIAL=(SELECT x_nom_distrito FROM dba.distrito_judicial Noholdlock WHERE c_distrito=i.c_distrito),
            SEDE=(SELECT upper(x_desc_sede) FROM dba.sede Noholdlock WHERE c_distrito=i.c_distrito AND c_sede=i.c_sede),
            NRO_DEPENDENCIA_SIJ=i.n_instancia_id,
            NOMBRE_DEPENDENCIA_SIJ=i.x_nom_instancia,
            TIPO_ORGANO=(SELECT x_nom_org_jurisd FROM dba.organo_jurisdiccional Noholdlock WHERE c_org_jurisd=i.c_org_jurisd),
            ESPECIALIDAD=(SELECT x_desc_especialidad FROM dba.especialidad Noholdlock WHERE c_especialidad=ie.c_especialidad),
            SUB_ESPECIALIDAD=(SELECT x_desc_especialidad FROM dba.especialidad Noholdlock WHERE c_especialidad=ie.c_sub_especialidad),
            FUNCION=(SELECT OFIFUNDESCRIP FROM dba.M_OFICINAS_FUNCION Noholdlock WHERE N_FUNCION=ie.n_funcion),
            NRO_EXPEDIENTE=e.x_formato,
            TIPO_EXPEDIENTE=e.l_ind_exp,
            PROCESO=(SELECT x_desc_proceso FROM dba.proceso_maestro Noholdlock WHERE c_proceso=ie.c_proceso),
            MOTIVO_INGRESO=(SELECT x_desc_motivo_ingreso FROM dba.motivo_ingreso_maestro Noholdlock WHERE c_motivo_ingreso=ie.c_motivo_ingreso),
            MATERIA_DELITO=upper(ISNULL((SELECT x_desc_materia FROM dba.materia_maestro Noholdlock WHERE c_materia=ma.c_materia),(SELECT x_n_articulo + ' - ' + x_desc_articulo FROM dba.delito_articulo Noholdlock WHERE c_delito=e.c_delito AND c_item=e.c_item))),
            ESTADO=(SELECT x_desc_estado FROM dba.estado_maestro Noholdlock WHERE c_estado=ee.c_estado),
            TIPO_VARIABLE='AUDIENCIAS',
            RESOLUCION=convert(VARCHAR(1000),NULL),
            ACTO_PROCESAL=convert(VARCHAR(400),NULL),
            HITO=convert(VARCHAR(100),NULL),
            ESTADO_RESOLUCION=convert(VARCHAR(1000),NULL),
            NOTIFICACION=convert(VARCHAR(1000),NULL),
            ENCARGADO_NOTIFICACION=convert(VARCHAR(1000),NULL),
            ESTADO_NOTIFICACION=convert(VARCHAR(1000),NULL),
            FECHA_REGISTRO=isnull(a.f_fin_real,a.f_termino),
            AUDIENCIA=CASE WHEN a.l_pendiente='N' THEN 'AUDIENCIAS REALIZADAS' ELSE 'AUDIENCIAS PROGRAMADAS' END,
            TIPO_AUDIENCIA=(SELECT x_desc_audiencia FROM dba.tipo_audiencia Noholdlock WHERE c_audiencia=a.c_audiencia),
            INICIO_AUDIENCIA=a.f_inicio,
            TERMINO_AUDIENCIA=a.f_termino,
            PROGRAMADA_ESTADO=CASE WHEN a.l_pendiente='S' and a.f_inicio<getdate() THEN 'CADUCADA'  -- Espacios corregidos
                                  WHEN a.l_pendiente='S' and a.f_inicio>getdate() THEN 'PROGRAMADA' -- Espacios corregidos
                                  WHEN a.l_pendiente='A' and a.f_inicio<getdate() THEN 'ANULADA' ELSE 'ATENDIDA' END,
            REALIZADA_ESTADO=(SELECT CASE WHEN c_estado='07' OR c_estado_gen='07' THEN 'NO REALIZADA'
                                         WHEN c_estado='08' OR c_estado_gen='08' THEN 'FRUSTRADA'
                                         WHEN c_estado='09' OR c_estado_gen='09' THEN 'SUSPENDIDA' ELSE 'CONCLUIDA' END FROM dba.audiencia_estado Noholdlock WHERE c_estado=a.c_estado),
            REALIZADA_SUB_ESTADO=(SELECT upper(x_desc_estado) FROM dba.audiencia_estado Noholdlock WHERE c_estado=a.c_estado),
            DURACION=(SELECT MAX(f_duracion) FROM dba.audiencia za Noholdlock WHERE za.n_sala=a.n_sala AND za.c_audiencia=a.c_audiencia AND za.n_programacion=a.n_programacion ),
            FECHA_ACTA=(SELECT MAX(f_resolucionEditor) FROM dba.audiencia za Noholdlock WHERE za.n_sala=a.n_sala AND za.c_audiencia=a.c_audiencia AND za.n_programacion=a.n_programacion ),
            RANGO_EDAD = isnull((SELECT CASE WHEN m.c_tipo_alerta = '1' THEN 'De 60 y 74' ELSE 'De 75 a más' END FROM dba.MovAdultoMayorListado m Noholdlock WHERE ie.n_unico=m.n_unico AND ie.n_incidente=m.n_incidente),'Menor a 60'),
            TOTAL=1,
            NRO_DEPENDENCIA_SIGA=(SELECT max(n_dependencia) FROM dba.cfg_instancia_dependencia Noholdlock WHERE n_anio=2025 AND n_instancia_id=i.n_instancia_id AND l_estado='S')
        FROM dba.expediente e Noholdlock
        INNER JOIN dba.instancia_expediente ie Noholdlock ON ie.n_unico=e.n_unico AND ie.n_incidente=e.n_incidente
        INNER JOIN dba.expediente_estado ee Noholdlock ON ie.n_unico=ee.n_unico AND ie.n_incidente=ee.n_incidente
        INNER JOIN dba.agenda a Noholdlock ON ie.n_unico=a.n_unico AND ie.n_incidente=a.n_incidente AND ie.f_ingreso=a.f_ingreso
        INNER JOIN dba.instancia i Noholdlock ON ie.c_distrito=i.c_distrito AND ie.c_provincia=i.c_provincia AND ie.c_instancia=i.c_instancia
        LEFT JOIN dba.materia_expediente ma Noholdlock ON ie.n_unico=ma.n_unico AND ie.n_incidente=ma.n_incidente AND ie.f_ingreso=ma.f_ingreso
        WHERE a.f_inicio>='20251117' AND a.f_inicio<'20251118'
        AND ee.l_ultimo='S'
        AND isnull(e.l_anulado,'N') = 'N'
        AND isnull(e.l_acumulado,'N') = 'N'
    ) t
    """
    
    try:
        with pyodbc.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                
                cursor.execute(sql_query)
                rows = cursor.fetchall()
                
                column_names = [column[0] for column in cursor.description]
                
                for row in rows:
                    data_audiencias.append(dict(zip(column_names, row)))
                
        # La conexión y el cursor se cierran automáticamente aquí

    except pyodbc.Error as db_error:
        # Maneja errores específicos de la base de datos (Sybase/SQL Anywhere)
        print("❌ Error de ODBC/DB:", db_error)
        messages.error(request, f'❌ Error en la base de datos: {db_error}')
    except Exception as e:
        # Maneja otros errores (conexión, Python, etc.)
        print("❌ Error general al consultar audiencias:", e)
        messages.error(request, f'❌ Error general al cargar las audiencias: {e}')
        
    contexto = {
        'data_audiencias': data_audiencias,
    }
    
    return render(request, 'main/Reportes/audiencias.html', contexto)






def resoluciones(request):
    return render(request, 'main/Reportes/resoluciones.html')

def notificacion(request):
    return render(request, 'main/Reportes/notificaciones.html')

def ingresos(request):
    return render(request, 'main/Reportes/ingresos.html')
# ------- Fin Reportes -------

# ------ Paginas de Visitas ------
def mostrar_registro_usuario(request):
    """Muestra el formulario para registrar un nuevo t_Usuario."""
    form = UsuarioForm()
    return render(request, 'main/registrar_usuario.html', {'form_usuario': form})

def registrar_usuario(request):
    """Procesa el envío del formulario POST para crear un nuevo t_Usuario."""
    if request.method == 'POST':
        form = UsuarioForm(request.POST)
        if form.is_valid():
            try:
                usuario = form.save()
                messages.success(request, f'✅ Persona registrada ({usuario.f_dni}). Ingrese el DNI para registrar la visita.')
                return redirect(reverse('visitas_url')) 
            except IntegrityError: 
                messages.error(request, '❌ Error: Ya existe una persona registrada con ese DNI.')
            except Exception as e:
                 messages.error(request, f'❌ Error al registrar la persona: {e}')
                 
            return redirect(reverse('visitas_url')) 
        else:
            # Si es inválido, vuelve a mostrar la página con los datos y errores
            return render(request, 'main/registrar_usuario.html', {'form_usuario': form})
            
    return redirect(reverse('mostrar_registro_usuario_url'))


# ------------------------------------------------------------------
# NUEVA VISTA API PARA BUSCAR USUARIO POR DNI (AJAX)
# ------------------------------------------------------------------

def buscar_usuario_por_dni(request):
    """Busca un usuario por DNI y devuelve los datos en formato JSON."""
    if request.method == 'GET' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        dni = request.GET.get('dni', None)
        
        if not dni:
            return JsonResponse({'status': 'error', 'message': 'DNI no proporcionado'}, status=400)

        try:
            usuario = t_Usuario.objects.get(f_dni=dni)
            
            # Formatear el nombre completo para mostrarlo en el frontend
            nombre_completo = f"{usuario.f_apellido_paterno} {usuario.f_apellido_materno}, {usuario.f_nombre}"
            
            return JsonResponse({
                'status': 'success',
                'existe': True,
                'nombre_completo': nombre_completo,
                'dni': usuario.f_dni
            })

        except t_Usuario.DoesNotExist:
            return JsonResponse({
                'status': 'success',
                'existe': False,
                'message': f'DNI "{dni}" no registrado.'
            })
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    
    # Si no es una petición AJAX o no es GET, simplemente redirige
    return redirect(reverse('visitas_url'))

# ------------------------------------------------------------------
# VISTAS DE REGISTRO DE VISITA (Página Principal)
# ------------------------------------------------------------------

def visitas(request):
    """Muestra la página principal con oficinas y visitas activas."""
    
    # 1. Datos para la lista desplegable de oficinas
    oficinas = Oficina.objects.all()

    # 2. Obtener las visitas activas (f_salida es NULL)
    visitas_activas = t_Visita.objects.filter(f_salida__isnull=True).select_related('f_usuario', 'f_oficina_destino')
    
    contexto = {
        'oficinas': oficinas, # Lista de oficinas para el <select>
        'visitas_activas': visitas_activas, # Lista de visitas para la tabla
    }
    
    return render(request, 'main/visitas.html', contexto)

def registrar_visita(request):
    """Registra la ENTRADA de una Visita a una oficina."""
    if request.method == 'POST':
        dni = request.POST.get('dni')
        oficina_id = request.POST.get('oficina_id')

        if not dni or not oficina_id:
            messages.error(request, '❌ Error: Debe ingresar DNI y seleccionar una oficina.')
            return redirect(reverse('visitas_url'))
        
        try:
            # 1. Buscar al usuario por DNI
            usuario = t_Usuario.objects.get(f_dni=dni)
            
            # 2. Buscar la oficina
            oficina = Oficina.objects.get(id=oficina_id)
            
            # 3. Verificar si el usuario ya tiene una visita activa
            if t_Visita.objects.filter(f_usuario=usuario, f_salida__isnull=True).exists():
                 messages.warning(request, f'⚠️ El usuario {usuario.f_nombre} ya tiene una visita activa.')
                 return redirect(reverse('visitas_url'))

            # 4. Crear la nueva entrada de visita
            t_Visita.objects.create(
                f_usuario=usuario,
                f_oficina_destino=oficina
            )
            messages.success(request, f'✅ Entrada registrada para {usuario.f_nombre} a {oficina.f_nombre}.')
            
        except t_Usuario.DoesNotExist:
            messages.error(request, f'❌ Error: El DNI "{dni}" no está registrado. Use el botón "Nuevo" para registrar a la persona.')
        except Oficina.DoesNotExist:
            messages.error(request, '❌ Error: La oficina seleccionada no es válida.')
        except Exception as e:
            messages.error(request, f'❌ Ocurrió un error inesperado al registrar la visita: {e}')

        return redirect(reverse('visitas_url'))
    
    return redirect(reverse('visitas_url'))

def registrar_salida(request, visita_id):
    """Registra la SALIDA de una Visita."""
    if request.method == 'POST':
        try:
            visita = get_object_or_404(t_Visita, id=visita_id, f_salida__isnull=True)
            visita.f_salida = timezone.now()
            visita.save()
            
            messages.success(request, f'✅ Salida registrada para {visita.f_usuario.f_nombre}.')
        
        except Exception as e:
            messages.error(request, f'❌ Error al registrar la salida: {e}')
            
        return redirect(reverse('visitas_url'))
    
    return redirect(reverse('visitas_url'))
# ------ Fin Visitas -------





def charts(request):
    chart_data = {'labels': [], 'series': []}
    
    # 1. Definir la consulta agrupada (asumiendo Noviembre 2025)
    sql_query_chart = """
        SELECT
            i.x_nom_instancia AS NOMBRE_DEPENDENCIA_SIJ,  -- <-- CORRECCIÓN AQUÍ
            CONVERT(VARCHAR(10), a.f_inicio, 101) AS DIA_AUDIENCIA,
            CAST(a.f_inicio AS DATE) as FECHA_ORDEN,
            COUNT(*) AS TOTAL_AUDIENCIAS
        FROM dba.expediente e Noholdlock
        INNER JOIN dba.instancia_expediente ie Noholdlock ON ie.n_unico=e.n_unico AND ie.n_incidente=e.n_incidente
        INNER JOIN dba.expediente_estado ee Noholdlock ON ie.n_unico=ee.n_unico AND ie.n_incidente=ee.n_incidente
        INNER JOIN dba.agenda a Noholdlock ON ie.n_unico=a.n_unico AND ie.n_incidente=a.n_incidente AND ie.f_ingreso=a.f_ingreso
        INNER JOIN dba.instancia i Noholdlock ON ie.c_distrito=i.c_distrito AND ie.c_provincia=i.c_provincia AND ie.c_instancia=i.c_instancia
        WHERE a.f_inicio>='20251101' AND a.f_inicio<'20251201' 
        AND ee.l_ultimo='S'
        AND isnull(e.l_anulado,'N') = 'N'
        AND isnull(e.l_acumulado,'N') = 'N'
        GROUP BY 
            i.x_nom_instancia,  -- <-- Y AQUÍ
            CONVERT(VARCHAR(10), a.f_inicio, 101), 
            CAST(a.f_inicio AS DATE)
        ORDER BY FECHA_ORDEN, i.x_nom_instancia
        """
    # Estructuras para organizar los datos
    audiencias_por_juzgado_por_dia = defaultdict(lambda: defaultdict(int))
    dias_unicos = set()
    juzgados_unicos = set()
    
    try:
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        cursor.execute(sql_query_chart)
        rows = cursor.fetchall()
        
        # 2. Procesar los resultados de la DB
        for row in rows:
            nombre_juzgado = row[0]
            dia_str = row[1] # Ej: '11/01/2025'
            total = row[3]
            
            juzgados_unicos.add(nombre_juzgado)
            dias_unicos.add(dia_str)
            
            audiencias_por_juzgado_por_dia[nombre_juzgado][dia_str] = total
            
        cursor.close()
        conn.close()

        # 3. Preparar los datos para Chartist.js
        
        # Ordenar los días (labels) cronológicamente
        # Convertimos los string de fecha a objetos date para ordenar, luego a strings de día
        dias_ordenados = sorted(
            [datetime.datetime.strptime(d, '%m/%d/%Y').day for d in dias_unicos]
        )
        
        # Convertir los días ordenados a strings para labels
        chart_data['labels'] = [str(d) for d in dias_ordenados]

        # Crear las series
        juzgados_ordenados = sorted(list(juzgados_unicos))
        
        for juzgado in juzgados_ordenados:
            serie_data = []
            
            for dia in dias_ordenados:
                # Formato de búsqueda de clave: '11/01/2025'
                # Creamos el string de fecha para buscar el conteo en el defaultdict
                dia_key = f"11/{dia:02d}/2025" # Asume que el mes es 11 y año 2025
                
                # Obtener el total, si no existe (cero audiencias ese día), retorna 0
                total = audiencias_por_juzgado_por_dia[juzgado].get(dia_key, 0)
                serie_data.append(total)
            
            chart_data['series'].append({
                'name': juzgado,
                'data': serie_data
            })
            
    except Exception as e:
        print("❌ Error en la generación del gráfico:", e)
        messages.error(request, f'❌ Error al generar datos del gráfico: {e}')
        
    contexto = {
        # Convertimos el diccionario Python a una cadena JSON para pasarlo al JavaScript
        'chart_data_json': json.dumps(chart_data)
    }
    
    return render(request, 'main/charts.html', contexto) # Asumo que tu plantilla se llama charts.html




def panels(request):
    return render(request, 'mainApp/panels.html')

def notifications(request):
    return render(request, 'mainApp/notifications.html')

def tables(request):
    return render(request, 'mainApp/tables.html')

def typography(request):
    return render(request, 'mainApp/typography.html')

def icons(request):
    return render(request, 'mainApp/icons.html')


