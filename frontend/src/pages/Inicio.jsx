
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import styles from '../styles/Inicio.module.css';

function Inicio() {

    const [fincas, setFincas] = useState([]);
    const [error, setError] = useState('');

    useEffect(() => {
        fetch('http://127.0.0.1:8000/fincas')
            .then(respuesta => {
                if (!respuesta.ok) {
                    throw new Error('No se pudieron cargar las fincas');
                }

                return respuesta.json();
            })
            .then(datos => {
                setFincas(datos);
            })
            .catch(error => {
                setError(error.message);
            });
    }, []);

    const superficieTotal = fincas.reduce(
        (total, finca) => total + Number(finca.superficie_ha),
        0
    );
    return (
        <section className={styles.inicio}>

            <div className={styles.bienvenida}>
                <h1>Bienvenido a Dendron</h1>
                <p>
                    Gestiona tus fincas y consulta sus parcelas catastrales.
                </p>
            </div>

            {error && (
                <p className={styles.mensajeError}>{error}</p>
            )}

            <div className={styles.resumen}>
                <div className={styles.tarjeta}>
                    <span>Fincas registradas</span>
                    <strong>{fincas.length}</strong>
                </div>

                <div className={styles.tarjeta}>
                    <span>Superficie total</span>
                    <strong>{superficieTotal.toFixed(2)} ha</strong>
                </div>
            </div>

            <div className={styles.accesos}>
                <h2>Accesos rápidos</h2>

                <div className={styles.accesosGrid}>
                    <Link to="/fincas" className={styles.acceso}>
                        <h3>Mis fincas</h3>
                        <p>Consulta tus fincas y sus parcelas.</p>
                    </Link>

                    <Link to="/fincas/nueva" className={styles.acceso}>
                        <h3>Crear nueva finca</h3>
                        <p>Registra una finca en la plataforma.</p>
                    </Link>
                </div>
            </div>

        </section>
    );
}

export default Inicio;
