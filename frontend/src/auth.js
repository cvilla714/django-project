import { gql, useMutation } from '@apollo/client';
import { useNavigate } from 'react-router-dom';

const LOGIN_USER = gql`
  mutation LoginUser($username: String!, $password: String!) {
    tokenAuth(username: $username, password: $password) {
      token
    }
  }
`;

// Signs the user in, keeps the token and opens the upload page
export function useLogin() {
  const navigate = useNavigate();
  const [loginUser, { client }] = useMutation(LOGIN_USER);

  return async (username, password) => {
    const result = await loginUser({ variables: { username, password } });
    localStorage.setItem('token', result.data.tokenAuth.token);
    await client.clearStore(); // Forget anything loaded for another user
    navigate('/upload');
  };
}

export function errorMessage(error) {
  return error.graphQLErrors?.length
    ? error.graphQLErrors[0].message
    : 'The server could not be reached. Please try again.';
}
