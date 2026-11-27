from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from infraestructura_db import Base, SessionLocal
from sqlalchemy.orm import relationship, joinedload

class Factura(Base):
    __tablename__ = "facturas"

    id = Column(Integer, primary_key=True)
    numero_factura = Column(Integer, nullable=False) #obligatorio
    paciente_id = Column(Integer,ForeignKey("pacientes.id"), nullable=False) #obligatorio

    fecha = Column(DateTime, nullable=False, default=datetime.utcnow) #Obligatorio
    fecha_vencimiento = Column( DateTime, nullable=True)
    estado = Column(String, nullable=False)#Abonada, Cancelada, Sin monto
    forma_pago = Column(String, nullable=False) #contado  credito 
    observacion = Column(String, nullable=True)

    #Columnas foraneas
    paciente = relationship("Paciente")
    def __repr__(self):#Este __repr__ es una variable especial que se encarga de ejecutarse cuando llamas al objeto creado con el molde es bueno para mirar que creaste o que se creo
        return f"<Factura {self.id})>"#el self es un espacio de memoria temporal para almacenar lo que contiene el objeto y posterior ponerlo en la varibale correspodiente es como el carrito que lleva las maletas de la recepion a la habitacion

class Detalles_compras(Base):
    __tablename__ = "detalles_compras"

    id = Column(Integer, primary_key=True)
    factura_id = Column(Integer, ForeignKey("facturas.id"), nullable=False)
    formula_id = Column(Integer,ForeignKey("formulas.id"), nullable=True)
    cantidad = Column(Integer, nullable=True)
    detalle = Column(String, nullable=False)
    valor_unidad = Column(Integer, nullable=True)

    def __repr__(self):#Este __repr__ es una variable especial que se encarga de ejecutarse cuando llamas al objeto creado con el molde es bueno para mirar que creaste o que se creo
        return f"<{self.id})>"#el self es un espacio de memoria temporal para almacenar lo que contiene el objeto y posterior ponerlo en la varibale correspodiente es como el carrito que lleva las maletas de la recepion a la habitacion


class Abonos(Base):
    __tablename__ = "abonos"

    id = Column(Integer, primary_key=True)
    factura_id = Column(Integer, ForeignKey("facturas.id"), nullable=False)
    fecha = Column(DateTime, nullable=False, default=datetime.utcnow)

    pago = Column(Integer, nullable=True)
    medio_pago = Column(String, nullable=True)

    def __repr__(self):#Este __repr__ es una variable especial que se encarga de ejecutarse cuando llamas al objeto creado con el molde es bueno para mirar que creaste o que se creo
            return f"<{self.id})>"#el self es un espacio de memoria temporal para almacenar lo que contiene el objeto y posterior ponerlo en la varibale correspodiente es como el carrito que lleva las maletas de la recepion a la habitacion
    


def listar_facturas():
    with SessionLocal() as db:
        facturas = db.query(Factura)\
                     .options(joinedload(Factura.paciente))\
                     .order_by(Factura.fecha).limit(20).all()
    return facturas


def crear_factura(paciente_id, formula_id, fecha, observacion, cantidad, detalle, valor_unidad, pago, forma_pago, medio_pago):
    with SessionLocal() as db:
        nueva_factura = Factura(
            numero_factura = db.query(Factura).count() + 1,  # Generar un número de factura consecutivo
            paciente_id=paciente_id, #datos que traigo del html porque ya existen 
            
            fecha=fecha,
            fecha_vencimiento=None,  # Puedes ajustar esto según tus necesidades
            estado="Sin monto",  # Estado inicial de la factura
            forma_pago=forma_pago,
            observacion=observacion)
        
        db.add(nueva_factura)
        db.flush() #usamos este porque commit no se ejecuta hasta que se cierre la sesion y necesitamos el id de la factura para crear los detalles de compras
        
        crear_detalles_compras(db,nueva_factura.id, formula_id, cantidad, detalle, valor_unidad)
        crear_abono(db, nueva_factura.id, fecha, pago, medio_pago)
        db.commit()
    return nueva_factura

def crear_detalles_compras(db, factura_id, formula_id, cantidad, detalle, valor_unidad):
    for cantidad_fila, detalle_fila, valor_fila in zip(cantidad, detalle, valor_unidad):
        nuevo_detalle = Detalles_compras(
            factura_id=factura_id,        # igual en todas las filas
            formula_id=formula_id,        # igual en todas las filas
            cantidad=cantidad_fila,       # varía por vuelta
            detalle=detalle_fila,
            valor_unidad=valor_fila
        )
        db.add(nuevo_detalle)

    db.flush()                            # una sola vez, afuera del ciclo

def crear_abono(db, factura_id, fecha, pago, medio_pago):
        nuevo_abono = Abonos(
            factura_id=factura_id,
            fecha=fecha,
            pago=pago,
            medio_pago=medio_pago
        )
        db.add(nuevo_abono)
        db.flush()


def buscar_factura(factura_id):
    with SessionLocal() as db:
          factura = db.query(Factura).filter(Factura.id == factura_id).first()
          detalles_compras = db.query(Detalles_compras).filter(Detalles_compras.factura_id == factura_id).all()
          abonos = db.query(Abonos).filter(Abonos.factura_id == factura_id).all()  
        return factura, detalles_compras, abonos