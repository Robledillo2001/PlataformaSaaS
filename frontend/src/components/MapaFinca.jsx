import { useEffect, useState } from 'react';
import { MapContainer, TileLayer, GeoJSON, useMap } from 'react-leaflet';
import { Link } from 'react-router-dom'
import L from 'leaflet'
import styles from "../styles/MapaFinca.module.css"

function AjustarVista({geometria}){
    const mapa = useMap();

    useEffect(()=>{
        if(!geometria) return;

        const limites = L.geoJSON(geometria).getBounds();

        mapa.fitBounds(limites,{
            padding:[50,50],
            maxZoom:16
        })
    },[mapa, geometria])
    return null;
}

function MapaFinca({id}) {

    const [finca, setFinca] = useState(null);
    const[error, setError] = useState(null);

    useEffect(()=>{
        fetch(`http://127.0.0.1:8000/fincas/${id}`)
        .then(respuesta=>{
            if(!respuesta.ok){
                throw new Error('No se encontro la finca');
            }
            return respuesta.json();
        })
        .then(datos=>{
            setFinca(datos);
        })
        .catch(error =>{
            setError(error.message);
        })
    },[id]);

    if(error){
        return <p>Error: {error}</p>
    }

    if(!finca){
        return <p>Cargando finca...</p>
    }

    return ( 
        <section>
            <Link
                to="/fincas"
                style={{
                    display: 'inline-block',
                    backgroundColor: '#28634D',
                    color: 'white',
                    padding: '11px 18px',
                    borderRadius: '8px',
                    textDecoration: 'none',
                    fontWeight: 600,
                    transition: 'background-color 0.2s',
                    boxSizing: 'border-box'
                }}
            >
                ← Volver a mis fincas
            </Link>
            <div className={styles.mapaSeccion}>
                <div>
                    <h2>{finca.nombre}</h2>
                    <p>Visualizacion de la finca y sus parcelas</p>
                </div>

                <div className={styles.estadoCatastro}>
                    <strong>Estado del Catastro:</strong>
                    <span>{finca.capas[0].estado}</span>

                    {finca.capas[0].motivo && (
                        <p>{finca.capas[0].motivo}</p>
                    )}
                </div>
            </div>

            <div className={styles.mapaResumen}>
                <div className={styles.mapaDato}>
                    <span>Superficie</span>
                    <strong>{Number(finca.superficie_ha).toFixed(2)} ha</strong>
                </div>
                <div className={styles.mapaDato}>
                    <span>Parcelas</span>
                    <strong>{finca.parcelas.length}</strong>
                </div>
            </div>

            <div className={styles.mapaContenedor}>
                <MapContainer
                    center={[40.25,-2.08]}
                    zoom={16}
                    style={{height: '550px', width: '100%'}}
                >
                    <TileLayer
                        attribution='&copy; OpenStreetMap'
                        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    />

                    <AjustarVista geometria={finca.geojson}/>

                    {finca.parcelas.map((parcela)=>(
                        <GeoJSON
                            key={parcela.refcat}
                            data={parcela.geojson}
                            style={{
                                color: '#28634D',
                                weight: 2,
                                fillColor: '#78A66A',
                                fillOpacity: 0.4
                            }}
                            onEachFeature={(feature, layer) => {

                                const contenido = `
                                    <div>
                                        <h3>Parcela catastral</h3>
                                        <p><strong>Referencia:</strong> ${parcela.refcat}</p>
                                        <p><strong>Superficie dentro:</strong> ${Number(parcela.ha_dentro).toFixed(4)} ha</p>
                                        <p><strong>Porcentaje de finca:</strong> ${Number(parcela.pct_finca).toFixed(2)} %</p>
                                        <p><strong>Porcentaje de parcela:</strong> ${Number(parcela.pct_parcela).toFixed(2)} %</p>
                                    </div>
                                `;

                                layer.bindPopup(contenido);

                                layer.on('click', () => {
                                    layer.openPopup();
                                });
                            }}
                        />
                    ))}
                    <GeoJSON
                        data={finca.geojson}
                        interactive={false}
                        style={{
                            color: '#E05A47',
                            weight: 4,
                            fillOpacity: 0
                        }}
                    />
                </MapContainer>
            </div>
            <div className={styles.mapaLeyenda}>
                <div className={styles.leyendaElemento}>
                    <span
                        style={{
                            display: 'inline-block',
                            width: '16px',
                            height: '12px',
                            backgroundColor: '#78A66A',
                            border: '2px solid #28634D',
                            flexShrink: 0
                        }}
                    ></span>
                    <span>Parcelas catastrales</span>
                </div>

                <div className={styles.leyendaElemento}>
                    <span
                        style={{
                            display: 'inline-block',
                            width: '16px',
                            height: '12px',
                            backgroundColor: 'transparent',
                            border: '2px solid #E05A47',
                            flexShrink: 0
                        }}
                    ></span>
                    <span>Límite de la finca</span>
                </div>
            </div>
        </section>
     );
}

export default MapaFinca;