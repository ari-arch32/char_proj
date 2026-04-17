# Empezar nucleo del proyecto

Se requiere empezar con la creacion de las estructuras de los proyectos, es decir, el alta del servidor, del processo sse de chunks y del frontend.

La esturctura del backend es la siguiente

-> src codigo del backend
---> controllers -> los controladores, encargados de manejar y convertir los DTO de entrada a argumentos que necesita el servicio, y devolver la respuesta del servicio en un DTO de respuesta en el que sirve para evitar filtracion de datos sencibles
---> services -> Los encargados de manejar la logica de negocio de la aplicacion, 
---> repositories -> encargados de manejar la lectura y escritura de objetos y documentos de la aplicacion, o involucre llamadas a servicios externos como modelos llm y de embedding
---> utils -> uso de funciones que son usados en la logica del negocio pero que no involucra ningun tipo de servicio externo
---> routers -> enrutadores de aplicacion



La estructura de frontend se va a utilizar la estandar para React:

assets/	Archivos estaticos como imagenes, CSS global, y fuentes.
components/ Componentes de UI reutilizables (ejem., Button, Modal, Input).
hooks/	React Hooks personalizados usados en mutiples partes de la aplicacion
pages/  Componentes de nivel de vista que representan rutas especificas.
services/ Interacciones logicas con la API	(ejem., instancias de Axios).
utils/	Fuinciones puras de helper (ejem., formateo de fecha, validacion).
context/	Archivos de administracion de estados globales(Context API o Redux).
