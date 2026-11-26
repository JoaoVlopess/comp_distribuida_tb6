package musicservice.adapters.soap;

import org.springframework.core.io.ClassPathResource;
import org.w3c.dom.Document;
import org.w3c.dom.Element;
import org.w3c.dom.Node;
import org.xml.sax.SAXException;

import javax.xml.XMLConstants;
import javax.xml.parsers.DocumentBuilderFactory;
import javax.xml.parsers.ParserConfigurationException;
import javax.xml.transform.dom.DOMSource;
import javax.xml.validation.Schema;
import javax.xml.validation.SchemaFactory;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

final class SoapContract {
    static final String NS = "urn:music:service:v1";
    private final String wsdl;
    private final String originalAddress;
    private final Schema schema;

    SoapContract() throws Exception {
        try (var stream = new ClassPathResource("contracts/music.wsdl").getInputStream()) {
            byte[] bytes = stream.readAllBytes();
            wsdl = new String(bytes, StandardCharsets.UTF_8);
            var factory = DocumentBuilderFactory.newDefaultNSInstance();
            factory.setFeature(XMLConstants.FEATURE_SECURE_PROCESSING, true);
            var parsed = factory.newDocumentBuilder().parse(new ByteArrayInputStream(bytes));
            originalAddress = ((Element) parsed.getElementsByTagNameNS("http://schemas.xmlsoap.org/wsdl/soap/", "address")
                    .item(0)).getAttribute("location");
            var standalone = factory.newDocumentBuilder().newDocument();
            var element = (Element) standalone.importNode(
                    parsed.getElementsByTagNameNS(XMLConstants.W3C_XML_SCHEMA_NS_URI, "schema").item(0), true);
            standalone.appendChild(element);
            inheritNamespaces(parsed.getDocumentElement(), element);
            var schemas = SchemaFactory.newInstance(XMLConstants.W3C_XML_SCHEMA_NS_URI);
            schemas.setProperty(XMLConstants.ACCESS_EXTERNAL_SCHEMA, "");
            schemas.setProperty(XMLConstants.ACCESS_EXTERNAL_DTD, "");
            schema = schemas.newSchema(new DOMSource(standalone));
        }
    }

    private void inheritNamespaces(Element definitions, Element schemaRoot) {
        var attributes = definitions.getAttributes();
        for (int i = 0; i < attributes.getLength(); i++) {
            Node attribute = attributes.item(i);
            if (XMLConstants.XMLNS_ATTRIBUTE_NS_URI.equals(attribute.getNamespaceURI())) {
                schemaRoot.setAttributeNS(attribute.getNamespaceURI(), attribute.getNodeName(), attribute.getNodeValue());
            }
        }
    }

    String wsdl(String address) {
        return wsdl.replace(originalAddress, address.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace("\"", "&quot;"));
    }

    void validate(Element payload) throws SAXException {
        try {
            schema.newValidator().validate(new DOMSource(payload));
        } catch (IOException error) {
            throw new IllegalStateException("Falha ao validar XML", error);
        }
    }

    static Document document() {
        try {
            return DocumentBuilderFactory.newDefaultNSInstance().newDocumentBuilder().newDocument();
        } catch (ParserConfigurationException error) {
            throw new IllegalStateException("Falha ao criar documento DOM", error);
        }
    }

    static List<Element> children(Element parent) {
        var children = new ArrayList<Element>();
        for (Node child = parent.getFirstChild(); child != null; child = child.getNextSibling()) {
            if (child instanceof Element element) {
                children.add(element);
            }
        }
        return children;
    }

    static Element append(Element parent, String name) {
        var element = parent.getOwnerDocument().createElementNS(NS, "m:" + name);
        parent.appendChild(element);
        return element;
    }
}
