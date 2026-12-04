import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import styles from '../styles/ListadoFincas.module.css'

function ListadoFincas(){
    const [fincas, setFincas] =useState([]);
    const [cargando, setCargando] = useState(true);
    const [error, setError] = useState(null);

    useEffect(()=>{
        fetch('http://127.0.0.1:8000/fincas')
            .then(respuesta =>{
                if(!respuesta.ok){
                    throw new Error('No se pudieron cargar las fincas')
                }
                return respuesta.json()
            })
            .then(datos =>{
                setFincas(datos)
            })
            .catch(error =>{
                setError(error.message)
            })
            .finally(()=>{
                setCargando(false)
            })
    },[])
    if (cargando) {
        return <p>Cargando fincas...</p>
    }

    if (error) {
        return <p>Error: {error}</p>
    }
    return(
        <section className={styles.listado}>
            <div className={styles.cabecera}>
                <div>
                    <h2>Mis fincas</h2>
                    <p>Consulta y gestiona tus explotaciones agrícolas.</p>
                </div>

                <Link to="/fincas/nueva" className={styles.botonNuevo}>
                    Añadir finca
                </Link>
            </div>

            {fincas.length === 0 ? (
                <div className={styles.estado}>
                    No hay fincas registradas
                </div>
            ) : (
                <div className={styles.contenedorFincas}>
                    {fincas.map(finca => (
                        <article key={finca.id} className={styles.tarjeta}>
                            <h3>{finca.nombre}</h3>

                           <p className={styles.superficie}>
                                Superficie registrada:
                                <br />
                                <strong>
                                    {Number(finca.superficie_ha).toFixed(2)} ha
                                </strong>
                            </p>

                            <Link to={`/fincas/${finca.id}`} className={styles.botonMapa}>
                                Ver mapa
                            </Link>
                        </article>
                    ))}
                </div>
            )}

        </section>
    )
}

export default ListadoFincas