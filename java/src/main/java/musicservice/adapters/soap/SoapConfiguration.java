package musicservice.adapters.soap;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.xml.soap.SOAPException;
import musicservice.config.DatabaseHealth;
import musicservice.domain.DomainException;
import org.slf4j.LoggerFactory;
import org.springframework.boot.web.servlet.ServletRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.ws.config.annotation.EnableWs;
import org.springframework.ws.context.MessageContext;
import org.springframework.ws.server.EndpointExceptionResolver;
import org.springframework.ws.server.endpoint.AbstractEndpointExceptionResolver;
import org.springframework.web.context.WebApplicationContext;
import org.springframework.ws.soap.saaj.SaajSoapMessage;
import org.springframework.ws.transport.http.MessageDispatcherServlet;
import org.xml.sax.SAXException;

import javax.xml.namespace.QName;
import java.util.Locale;

@Configuration(proxyBeanMethods = false)
@EnableWs
@Profile("soap")
class SoapConfiguration {
    @Bean
    SoapContract soapContract() throws Exception {
        return new SoapContract();
    }

    @Bean
    ServletRegistrationBean<MessageDispatcherServlet> soapServlet(
            WebApplicationContext context, SoapContract contract, DatabaseHealth database) {
        MessageDispatcherServlet servlet = new MessageDispatcherServlet(context) {
            @Override
            protected void doService(HttpServletRequest request, HttpServletResponse response) throws Exception {
                String path = request.getRequestURI().substring(request.getContextPath().length());
                if ("GET".equals(request.getMethod()) && "/health".equals(path)) {
                    database.check();
                    response.setContentType("application/json");
                    response.getWriter().write("{\"status\":\"ok\"}");
                    return;
                }
                if ("GET".equals(request.getMethod()) && "/".equals(path) && request.getParameter("wsdl") != null) {
                    response.setContentType("text/xml; charset=UTF-8");
                    response.getWriter().write(contract.wsdl(request.getRequestURL().toString()));
                    return;
                }
                if (!"/".equals(path)) {
                    response.sendError(HttpServletResponse.SC_NOT_FOUND);
                    return;
                }
                super.doService(request, response);
            }
        };
        var registration = new ServletRegistrationBean<>(servlet, "/*");
        registration.setLoadOnStartup(1);
        return registration;
    }

    @Bean
    EndpointExceptionResolver soapFaults() {
        var resolver = new AbstractEndpointExceptionResolver() {
            @Override
            protected boolean resolveExceptionInternal(MessageContext context, Object endpoint, Exception problem) {
                String code;
                String message;
                if (problem instanceof DomainException domain) {
                    code = (domain.code() == DomainException.Code.INTERNAL ? "Server." : "Client.")
                            + domain.code().name();
                    message = domain.getMessage();
                } else if (problem instanceof SAXException) {
                    code = "Client.SchemaValidationError";
                    message = problem.getMessage();
                } else {
                    LoggerFactory.getLogger(SoapConfiguration.class).error("Falha SOAP", problem);
                    code = "Server.INTERNAL";
                    message = "Erro interno";
                }
                try {
                    var envelope = ((SaajSoapMessage) context.getResponse()).getSaajMessage();
                    envelope.getSOAPBody().addFault(
                            new QName("http://schemas.xmlsoap.org/soap/envelope/", code, "SOAP-ENV"),
                            message, Locale.ROOT);
                } catch (SOAPException error) {
                    throw new IllegalStateException("Falha ao montar SOAP Fault", error);
                }
                return true;
            }
        };
        resolver.setOrder(0);
        return resolver;
    }
}
