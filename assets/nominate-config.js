/* Nominate for 2027: HubSpot form connection (Marketing > Forms).
   The site form has exactly the fields of the HubSpot form: First name, Last name, Work email, Your email + consent.
   `fields` maps each site input to the INTERNAL property name in HubSpot. If the HubSpot name of "Your email"
   is not "your_email", change it here (the site input names are firstname, lastname, email, your_email). */
window.NOMINATE = {
  portalId: '4172545',
  formId: 'f0885c88-e210-4b82-9e93-fb97c9d4ae29',
  fields: ['firstname', 'lastname', 'email', 'your_email']
};
