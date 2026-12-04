public with sharing class DigitClassifierService {
    // The same address as in the Remote Site Setting
    private static final String ENDPOINT = '__API_URL__/predict';

    @AuraEnabled
    public static Map<String, Object> predict(String image) {
        if (String.isBlank(image)) {
            throw fail('No picture was sent.');
        }
        HttpRequest request = new HttpRequest();
        request.setEndpoint(ENDPOINT);
        request.setMethod('POST');
        request.setHeader('Content-Type', 'application/json');
        request.setTimeout(60000);
        request.setBody(JSON.serialize(new Map<String, String>{ 'image' => image }));
        try {
            HttpResponse response = new Http().send(request);
            if (response.getStatusCode() != 200) {
                throw fail('The model service returned ' + response.getStatusCode());
            }
            return (Map<String, Object>) JSON.deserializeUntyped(response.getBody());
        } catch (CalloutException e) {
            throw fail('Could not reach the model service.');
        }
    }

    private static AuraHandledException fail(String message) {
        AuraHandledException error = new AuraHandledException(message);
        error.setMessage(message);
        return error;
    }
}
